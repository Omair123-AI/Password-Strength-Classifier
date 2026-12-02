"""Flask backend: loads the trained model and serves the frontend + /api/predict.
Run:  python app.py   ->  http://127.0.0.1:5000
Passwords are never stored or logged."""
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from feature_extraction import extract_features, get_suggestions

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "model"
FRONTEND_DIR = BASE_DIR / "frontend"

def _set_n_jobs_one(estimator):
    if hasattr(estimator, "n_jobs"):
        estimator.n_jobs = 1
    # Handle scikit-learn Pipelines and meta-estimators
    if hasattr(estimator, "named_steps"):
        for step in estimator.named_steps.values():
            _set_n_jobs_one(step)
    elif hasattr(estimator, "steps"):
        for _, step in estimator.steps:
            _set_n_jobs_one(step)
    elif hasattr(estimator, "estimator") and estimator.estimator is not None:
        _set_n_jobs_one(estimator.estimator)
    elif hasattr(estimator, "estimators_"):
        for sub in estimator.estimators_:
            if hasattr(sub, "n_jobs") or hasattr(sub, "named_steps") or hasattr(sub, "steps"):
                _set_n_jobs_one(sub)

model = joblib.load(MODEL_DIR / "password_model.pkl")
_set_n_jobs_one(model)
feature_columns = joblib.load(MODEL_DIR / "feature_columns.pkl")
dataset_labels = joblib.load(MODEL_DIR / "strength_labels.pkl")  # {0:'Weak',1:'Medium',2:'Strong'}
_name_file = MODEL_DIR / "best_model_name.txt"
model_name = _name_file.read_text().strip() if _name_file.exists() else "Random Forest"

# Dataset calls class 1 "Medium"; the assignment displays it as "Good".
DISPLAY = {0: "Weak", 1: "Good", 2: "Strong"}
MAX_LEN = 128

app = Flask(__name__, static_folder=None)
CORS(app)


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/<path:filename>")
def static_files(filename):
    return send_from_directory(FRONTEND_DIR, filename)


@app.get("/api/health")
def health():
    return jsonify(status="ok", model=model_name, features=feature_columns)


@app.post("/api/predict")
def predict():
    data = request.get_json(silent=True) or {}
    password = data.get("password")
    if not isinstance(password, str) or password == "":
        return jsonify(error="Please enter a password."), 400
    if len(password) > MAX_LEN:
        return jsonify(error=f"Password too long (max {MAX_LEN} characters)."), 400

    features = extract_features(password)

    # Safety rule: the model only counts letters/digits/symbols, so a password made
    # only of spaces looks like a normal "long" password to it. Force Weak.
    if password.strip() == "":
        response = jsonify(
            prediction=0, strength="Weak", dataset_label=dataset_labels[0],
            confidence=100.0, rule_based=True, features=features,
            suggestions=["Spaces alone are not a password. Use letters, numbers and symbols."],
            model=model_name,
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    X = pd.DataFrame([features])[feature_columns]  # same column order as training
    pred = int(model.predict(X)[0])
    proba = model.predict_proba(X)[0]
    confidence = float(max(proba))

    response = jsonify(
        prediction=pred,
        strength=DISPLAY[pred],
        dataset_label=dataset_labels[pred],
        confidence=round(confidence * 100, 1),
        probabilities={DISPLAY[int(c)]: round(float(p) * 100, 1)
                       for c, p in zip(model.classes_, proba)},
        features=features,
        suggestions=get_suggestions(password, features),
        model=model_name,
    )
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)