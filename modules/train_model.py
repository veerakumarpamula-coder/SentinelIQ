import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
from lightgbm import LGBMClassifier

from modules.preprocessing import clean_text


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(BASE_DIR, "data", "dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")


def train_model():
    os.makedirs(MODEL_DIR, exist_ok=True)

    data = pd.read_csv(DATASET_PATH)
    data = data.dropna(subset=["text", "label"])
    data["clean_text"] = data["text"].apply(clean_text)

    X = data["clean_text"]
    y = data["label"]

    print("Dataset size:", len(data))
    print("Classes:", y.value_counts().to_dict())

    if y.nunique() < 2:
        raise ValueError("Dataset needs at least two classes.")

    vectorizer = TfidfVectorizer(
        max_features=5000,
        ngram_range=(1, 2)
    )

    X_vectorized = vectorizer.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(
        X_vectorized,
        y,
        test_size=0.4,
        random_state=42,
        stratify=y
    )

    model = LGBMClassifier(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=5,
        random_state=42,
        verbosity=-1
    )

    print("Training SentinelIQ model...")
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("Accuracy:", accuracy_score(y_test, predictions))
    print(classification_report(y_test, predictions, zero_division=0))

    joblib.dump(model, os.path.join(MODEL_DIR, "threat_model.pkl"))
    joblib.dump(vectorizer, os.path.join(MODEL_DIR, "tfidf_vectorizer.pkl"))

    print("Model saved successfully!")


if __name__ == "__main__":
    train_model()
