import os
from pathlib import Path


class Config:
    """
    Centralized configuration for the AI Congestion Control Backend.
    Automatically adapts to Docker or local development environments.
    """

    # -------------------------------------------------------------------------
    # Base application paths
    # -------------------------------------------------------------------------
    BASE_DIR = Path(__file__).resolve().parent.parent
    APP_DIR = Path("/app") if Path("/app").exists() else BASE_DIR

    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "5000"))

    # -------------------------------------------------------------------------
    # Data / Database
    # -------------------------------------------------------------------------
    DATA_DIR = Path(os.getenv("DATA_DIR", str(APP_DIR / "data")))
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    DB_URL = os.getenv("DB_URL", f"sqlite:///{DATA_DIR}/db.sqlite3")

    # -------------------------------------------------------------------------
    # AI Model
    # -------------------------------------------------------------------------
    MODEL_PATH = Path(os.getenv("MODEL_PATH", str(APP_DIR / "ai" / "model" / "model.pkl")))
    MODEL_RETRAIN_INTERVAL_HOURS = int(os.getenv("MODEL_RETRAIN_INTERVAL_HOURS", "24"))

    # -------------------------------------------------------------------------
    # JWT / Security
    # -------------------------------------------------------------------------
    JWT_SECRET = os.getenv("JWT_SECRET", "change-me-secret")
    JWT_ALGO = os.getenv("JWT_ALGO", "HS256")
    TOKEN_EXP_HOURS = int(os.getenv("TOKEN_EXP_HOURS", "4"))
    ENABLE_2FA = os.getenv("ENABLE_2FA", "true").lower() == "true"

    # -------------------------------------------------------------------------
    # Alerting / Email Configuration
    # -------------------------------------------------------------------------
    SMTP_SERVER = os.getenv("SMTP_SERVER", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASS = os.getenv("SMTP_PASS", "")
    ALERT_TO = os.getenv("ALERT_TO", "")
    ALERT_UTIL_THRESH = float(os.getenv("ALERT_UTIL_THRESH", "80"))
    ALERT_QUEUE_THRESH = float(os.getenv("ALERT_QUEUE_THRESH", "85"))
    ALERT_LOG = Path(os.getenv("ALERT_LOG", str(DATA_DIR / "alerts.log")))

    # -------------------------------------------------------------------------
    # Grafana / Observability
    # -------------------------------------------------------------------------
    FIG_OUT = Path(os.getenv("FIG_OUT", str(APP_DIR / "fig_out")))
    FIG_OUT.mkdir(parents=True, exist_ok=True)

    GRAFANA_URL = os.getenv("GRAFANA_URL", "http://grafana:3000")
    AUTO_EXPORT_GRAFANA = os.getenv("AUTO_EXPORT_GRAFANA", "false").lower() == "true"
    RENDER_INTERVAL_MIN = int(os.getenv("RENDER_INTERVAL_MIN", "60"))

    # -------------------------------------------------------------------------
    # Demo / Simulation
    # -------------------------------------------------------------------------
    DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
    DEMO_INTERVAL_SEC = int(os.getenv("DEMO_INTERVAL_SEC", "5"))

    # -------------------------------------------------------------------------
    # Default credentials for initial DB setup
    # -------------------------------------------------------------------------
    ADMIN_DEFAULT_PASS = os.getenv("ADMIN_DEFAULT_PASS", "admin")
    EDITOR_DEFAULT_PASS = os.getenv("EDITOR_DEFAULT_PASS", "editor")
    VIEWER_DEFAULT_PASS = os.getenv("VIEWER_DEFAULT_PASS", "viewer")

    # -------------------------------------------------------------------------
    # Logging
    # -------------------------------------------------------------------------
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FORMAT = "%(asctime)s | %(levelname)s | %(message)s"

    # -------------------------------------------------------------------------
    # Utility
    # -------------------------------------------------------------------------
    @staticmethod
    def print_summary():
        """Prints the current configuration (for debugging in container)."""
        print("=== CONFIG SUMMARY ===")
        for key, val in Config.__dict__.items():
            if key.isupper():
                print(f"{key:25s}: {val}")
        print("=======================")
