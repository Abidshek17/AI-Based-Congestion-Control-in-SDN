from flask import Flask, request, jsonify, g
from flask_cors import CORS
import os, time, pickle, logging, traceback, random, threading, requests, math
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from prometheus_client import Counter, Gauge, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy import select
from models import init_db, make_session, User, Prediction, Policy
from config import Config
from alerts.email_alert import send_email_alert
import pyotp, jwt

# -----------------------------------------------------------------------------
# Basic setup
# -----------------------------------------------------------------------------
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": ["*"]}})
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

JWT_SECRET = os.getenv("JWT_SECRET", "change-me-secret")
JWT_ALGO = "HS256"

# -----------------------------------------------------------------------------
# Prometheus metrics
# -----------------------------------------------------------------------------
PRED_TOTAL = Counter("pred_total", "Total predictions", [])
PRED_CONGESTED = Counter("pred_congested", "Total congested predictions", [])
UTIL_G = Gauge("link_util", "Link utilization", ["link"])
QUEUE_G = Gauge("link_queue", "Link queue", ["link"])

# -----------------------------------------------------------------------------
# Database + model
# -----------------------------------------------------------------------------
engine = init_db(os.getenv("DB_URL", "sqlite:////app/data/db.sqlite3"))
Session = make_session(engine)

MODEL_PATH = os.getenv("MODEL_PATH", "/app/ai/model/model.pkl")
model = None

def load_model():
    global model
    try:
        with open(MODEL_PATH, "rb") as f:
            model = pickle.load(f)
        app.logger.info(f"✅ Model loaded from {MODEL_PATH}")
    except Exception as e:
        app.logger.error(f"❌ Model load error: {e}")
        model = None

load_model()

# -----------------------------------------------------------------------------
# Init default users & policy
# -----------------------------------------------------------------------------
with Session() as s:
    if not s.execute(select(User)).first():
        s.add_all([
            User(username="admin",  password_hash=generate_password_hash(os.getenv("ADMIN_DEFAULT_PASS", "admin")),  role="admin"),
            User(username="editor", password_hash=generate_password_hash(os.getenv("EDITOR_DEFAULT_PASS", "editor")), role="editor"),
            User(username="viewer", password_hash=generate_password_hash(os.getenv("VIEWER_DEFAULT_PASS", "viewer")), role="viewer"),
        ])
        s.commit()

    if not s.execute(select(Policy).where(Policy.status == "active")).first():
        s.add(Policy(
            name="policy_default",
            content="defaults:\n  action: reroute\n  reroute_port: 2\n",
            status="active",
            created_by="system"
        ))
        s.commit()

# -----------------------------------------------------------------------------
# JWT helpers
# -----------------------------------------------------------------------------
TOKENS = {}

def token_info(req):
    auth = req.headers.get("Authorization", "").strip()
    if not auth.startswith("Bearer "):
        return None
    token = auth.split(" ", 1)[1]
    meta = TOKENS.get(token)
    if not meta:
        return None
    if meta["exp"] < datetime.utcnow():
        TOKENS.pop(token, None)
        return None
    return meta

def require_role(req, roles=("editor", "admin")):
    meta = token_info(req)
    if not meta:
        return None, ("unauthorized", 401)
    if meta["role"] not in roles:
        return None, ("forbidden", 403)
    return meta, None

# -----------------------------------------------------------------------------
# JWT enforcement (for all non-public endpoints)
# -----------------------------------------------------------------------------
@app.before_request
def jwt_guard():
    exempt = {
        "/", "/health", "/login_jwt", "/refresh",
        "/metrics", "/metrics_prom", "/predict", "/static/ai_summary"
    }
    path = request.path
    if path in exempt or path.startswith("/static/") or path.startswith("/metrics"):
        return None
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return jsonify({"success": False, "error": "unauthorized"}), 401
    token = auth.split(" ", 1)[1]
    try:
        jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
        return None
    except Exception:
        return jsonify({"success": False, "error": "unauthorized"}), 401

# -----------------------------------------------------------------------------
# Middleware logging
# -----------------------------------------------------------------------------
@app.before_request
def start_timer():
    g.t = time.time()

@app.after_request
def log_request(resp):
    if hasattr(g, "t"):
        app.logger.info("%s %s - %.3fs", request.method, request.path, time.time() - g.t)
    return resp

# -----------------------------------------------------------------------------
# Core endpoints
# -----------------------------------------------------------------------------
@app.route("/", methods=["GET"])
@app.route("/health", methods=["GET"])
def health():
    """Health & status check endpoint"""
    return jsonify({"status": "running", "model_loaded": model is not None})

@app.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(force=True) or {}
    u = data.get("username", ""); p = data.get("password", "")
    with Session() as s:
        user = s.execute(select(User).where(User.username == u)).scalar_one_or_none()
        if not user or not check_password_hash(user.password_hash, p):
            return jsonify({"error": "invalid credentials"}), 401
    token = os.urandom(16).hex()
    TOKENS[token] = {
        "user": u, "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=4),
        "twofa_verified_until": datetime.utcnow()
    }
    return jsonify({
        "token": token,
        "role": user.role,
        "twofa_enabled": bool(user.twofa_secret),
        "expires_in_hours": 4
    })

# -----------------------------------------------------------------------------
# Metrics & prediction
# -----------------------------------------------------------------------------
@app.route("/metrics", methods=["GET"])
def metrics():
    def row(i):
        util = round(random.uniform(10, 95), 2)
        queue = round(random.uniform(0, 95), 2)
        link = f"s{i}-s{i+1}"
        UTIL_G.labels(link).set(util)
        QUEUE_G.labels(link).set(queue)
        return {"id": link, "util": util, "queue": queue}
    return jsonify({"links": [row(1), row(2), row(3)]})

@app.route("/metrics_prom")
def metrics_prom():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(force=True) or {}
    feats = data.get("features")
    if model is None:
        return jsonify({"error": "model not loaded"}), 500
    if not isinstance(feats, list) or len(feats) != 3:
        return jsonify({"error": "features must be [util,queue,bandwidth]"}), 400
    pred = int(model.predict([feats])[0])
    PRED_TOTAL.inc()
    if pred == 1:
        PRED_CONGESTED.inc()
    return jsonify({"prediction": pred})

# -----------------------------------------------------------------------------
# Demo mode & exporter threads (Flask 3.x safe)
# -----------------------------------------------------------------------------
def _demo_loop():
    import time
    while True:
        try:
            u = random.uniform(20, 60)
            q = random.uniform(10, 40)
            b = 0.6 * u + 0.4 * q
            if random.random() < 0.25:
                u = random.uniform(82, 96)
                q = random.uniform(80, 95)
                b = 0.6 * u + 0.4 * q + random.uniform(5, 15)
            requests.post("http://127.0.0.1:5000/predict",
                          json={"features": [round(u, 2), round(q, 2), round(b, 2)]},
                          timeout=3)
        except Exception:
            pass
        time.sleep(5)

def _exporter_loop():
    try:
        from tasks.export_grafana import run_loop
        run_loop(int(os.getenv("RENDER_INTERVAL_MIN", "60")))
    except Exception as e:
        print("[Exporter] failed:", e)

def _start_background_threads():
    if os.getenv("DEMO_MODE", "true").lower() == "true":
        threading.Thread(target=_demo_loop, daemon=True).start()
    if os.getenv("AUTO_EXPORT_GRAFANA", "false").lower() == "true":
        threading.Thread(target=_exporter_loop, daemon=True).start()
    app.logger.info("🧵 Background threads started.")

# -----------------------------------------------------------------------------
# App entry point
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    _start_background_threads()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)
