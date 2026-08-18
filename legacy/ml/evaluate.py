"""
Model Evaluation and Diagnostic Utility for TruthLens.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import joblib
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from ml.preprocessing import clean_text

def evaluate_saved_model(
    data_path: str = "data/synthetic_news.csv",
    model_path: str = "models/fake_news_model.pkl",
    vectorizer_path: str = "models/tfidf_vectorizer.pkl"
):
    """Evaluates the currently saved model artifacts against a dataset."""
    if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
        print("[ERROR] Model or vectorizer artifact not found.")
        return
        
    if not os.path.exists(data_path):
        print(f"[ERROR] Evaluation dataset not found at {data_path}.")
        return

    model = joblib.load(model_path)
    vectorizer = joblib.load(vectorizer_path)
    df = pd.read_csv(data_path)
    
    clean_texts = df['text'].apply(clean_text)
    X_vec = vectorizer.transform(clean_texts)
    y_true = df['label']
    y_pred = model.predict(X_vec)
    
    print("=" * 50)
    print("[EVALUATION REPORT]")
    print("=" * 50)
    print(f"Total Evaluated: {len(df)} samples")
    print(f"Overall Accuracy: {accuracy_score(y_true, y_pred) * 100:.2f}%")
    print("\nConfusion Matrix (Labels: REAL, FAKE):")
    print(confusion_matrix(y_true, y_pred, labels=['REAL', 'FAKE']))
    print("\nClassification Report:")
    print(classification_report(y_true, y_pred, zero_division=0))
    print("=" * 50)

if __name__ == "__main__":
    evaluate_saved_model()
