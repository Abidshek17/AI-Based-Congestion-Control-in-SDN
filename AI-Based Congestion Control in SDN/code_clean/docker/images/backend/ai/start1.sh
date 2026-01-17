#!/bin/bash
set -e

echo "🔧 Setting up Python virtual environment..."
python3 -m venv .venv

echo "📦 Activating virtual environment..."
source .venv/bin/activate

echo "⬇️ Installing required packages..."
pip install --upgrade pip
pip install numpy pandas scikit-learn flask flask-cors requests prometheus-client sqlalchemy pyotp PyJWT python-dotenv

echo "🧠 Training AI model..."
python3 train_model.py

echo "✅ Setup complete! Model training finished successfully."
