
import json, os, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
model = ROOT/'docker'/'images'/'backend'/'ai'/'model'/'model.pkl'
if not model.exists():
    print("Model not found. Training now...")
    os.system(f"python3 {ROOT/'docker'/'images'/'backend'/'ai'/'train_model.py'}")
else:
    age = time.time() - model.stat().st_mtime
    if age > 7*24*3600:
        print("Model older than 7 days. Retraining...")
        os.system(f"python3 {ROOT/'docker'/'images'/'backend'/'ai'/'train_model.py'}")
    else:
        print("Model is recent. No retrain needed.")
