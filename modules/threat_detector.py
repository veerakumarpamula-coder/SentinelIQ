import os
import joblib

from modules.preprocessing import clean_text

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "threat_model.pkl")
VECTORIZER_PATH = os.path.join(BASE_DIR, "models", "tfidf_vectorizer.pkl")


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError("Trained model not found.")

    if not os.path.exists(VECTORIZER_PATH):
        raise FileNotFoundError("TF-IDF vectorizer not found.")

    return joblib.load(MODEL_PATH), joblib.load(VECTORIZER_PATH)


def detect_threat(message):
    if not str(message).strip():
        raise ValueError("Please enter a valid message.")

    model, vectorizer = load_model()
    cleaned_message = clean_text(message)
    transformed_message = vectorizer.transform([cleaned_message])

    prediction = model.predict(transformed_message)[0]
    probabilities = model.predict_proba(transformed_message)[0]
    confidence = float(max(probabilities)) * 100

    risk_level = (
        "High" if prediction in ["phishing", "scam"]
        else "Medium" if prediction == "spam"
        else "Low"
    )

    return {
        "prediction": prediction,
        "confidence": round(confidence, 2),
        "risk_level": risk_level
    }
