import pickle, numpy as np
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parent / "model" / "model.pkl"

class Predictor:
    def __init__(self):
        self.model = self.load_model()

    def load_model(self):
        with open(MODEL_PATH, "rb") as f:
            return pickle.load(f)

    def predict(self, features):
        X = np.array([features])
        return int(self.model.predict(X)[0])