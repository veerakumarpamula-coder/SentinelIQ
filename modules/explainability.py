import os
import joblib

from modules.preprocessing import clean_text

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VECTORIZER_PATH = os.path.join(BASE_DIR, "models", "tfidf_vectorizer.pkl")


def explain_message(message, top_n=5):
    if not os.path.exists(VECTORIZER_PATH):
        raise FileNotFoundError("Vectorizer not found. Train the model first.")

    vectorizer = joblib.load(VECTORIZER_PATH)
    cleaned_message = clean_text(message)

    features = vectorizer.transform([cleaned_message])
    feature_names = vectorizer.get_feature_names_out()
    scores = features.toarray()[0]

    important_indices = scores.argsort()[::-1][:top_n]

    explanations = []

    for index in important_indices:
        if scores[index] > 0:
            explanations.append({
                "word": feature_names[index],
                "importance": round(float(scores[index]), 4)
            })

    return explanations
