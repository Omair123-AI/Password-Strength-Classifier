# Password Strength Classifier

ML project: a user enters a password, the Flask backend extracts features, a trained
Random Forest predicts the strength, and the frontend shows **Weak / Good / Strong** automatically as you type.

## Workflow
Kaggle dataset -> preprocessing & EDA -> feature extraction -> training/testing -> Flask + web UI -> prediction

## Project structure
```
Password-Strength-Classifier/
├── dataset/            data.csv (Kaggle; not committed)
├── notebook/           Password_Strength_Classifier.ipynb
├── model/              password_model.pkl, feature_columns.pkl, strength_labels.pkl,
├── backend/            app.py, feature_extraction.py
├── frontend/           index.html, style.css, script.js
├── .gitignore
├── requirements.txt
└── README.md
```

## Run
```bash 
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python backend/app.py
```
Open http://127.0.0.1:5000

## API
`POST /api/predict` with `{"password": "..."}` returns strength, confidence, class probabilities,
extracted features and suggestions. `GET /api/health` checks the model is loaded.

## Features used by the model (4)
uppercase_count, lowercase_count, digit_count, special_count

Password length is not a model feature. The backend still calculates it for the UI tiles and the tips.

## Dataset 
link: https://www.kaggle.com/datasets/bhavikbb/password-strength-classifier-dataset