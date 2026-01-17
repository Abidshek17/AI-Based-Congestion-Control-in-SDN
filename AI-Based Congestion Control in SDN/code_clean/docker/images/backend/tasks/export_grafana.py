
import os, time, requests
from datetime import datetime
from pathlib import Path

GRAFANA_URL = os.getenv("GRAFANA_URL","http://grafana:3000").rstrip("/")
FIG_DIR = Path(os.getenv("FIG_OUT","/app/fig_out"))
DASH_UID = os.getenv("DASH_UID","sdn-ai-demo")

def export_once():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.utcnow().strftime("%Y-%m-%d_%H-%M")
    url_full = f"{GRAFANA_URL}/render/d/{DASH_UID}"
    out = FIG_DIR / f"grafana_dashboard_{ts}.png"
    try:
        r = requests.get(url_full, timeout=30)
        if r.ok and r.content:
            out.write_bytes(r.content)
            return True, str(out)
        return False, f"HTTP {r.status_code}"
    except Exception as e:
        return False, str(e)

def run_loop(interval_min=60):
    interval = max(5, int(interval_min)) * 60
    while True:
        ok,msg = export_once()
        print(f"[Exporter] {datetime.utcnow().isoformat()} {'OK' if ok else 'FAIL'} {msg}")
        time.sleep(interval)

if __name__ == "__main__":
    run_loop(int(os.getenv("RENDER_INTERVAL_MIN","60")))
