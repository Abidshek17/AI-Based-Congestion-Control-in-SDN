# Step 1: Create a virtual environment
python3 -m venv .venv

# Step 2: Activate it
source .venv/bin/activate

# Step 3: Install all dependencies locally (safe)
pip install numpy pandas scikit-learn flask flask-cors requests prometheus-client sqlalchemy pyotp PyJWT python-dotenv
