import schedule, time, subprocess, os

INTERVAL_HOURS = int(os.getenv("MODEL_RETRAIN_INTERVAL_HOURS", "6"))

def retrain():
    print("🚀 Auto retraining started...")
    subprocess.run(["python3", "ai/train_model.py"], check=False)

schedule.every(INTERVAL_HOURS).hours.do(retrain)

print(f"🕒 Auto retrainer running every {INTERVAL_HOURS}h.")
while True:
    schedule.run_pending()
    time.sleep(60)