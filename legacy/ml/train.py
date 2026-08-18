"""
Model Training Pipeline for TruthLens.
Trains a calibrated Logistic Regression classifier with unigram+bigram TF-IDF.
"""

import os
import sys

# Ensure root workspace is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from ml.preprocessing import clean_text

def ensure_dataset(data_path: str = "data/synthetic_news.csv") -> pd.DataFrame:
    """Load existing dataset or generate balanced starter dataset if not present."""
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
        if 'text' in df.columns and 'label' in df.columns:
            return df
            
    print("[INFO] Dataset not found. Generating dataset using data_generator...")
    from src.data_generator import generate_synthetic_data
    generate_synthetic_data(n_samples=5000)
    return pd.read_csv(data_path)

def train_pipeline(
    data_path: str = "data/synthetic_news.csv",
    output_dir: str = "models"
) -> dict:
    """
    Executes full ML training pipeline.
    
    Returns:
        dict: Evaluation metrics dictionary.
    """
    print("=" * 60)
    print("[START] TruthLens ML Pipeline: Training & Evaluation")
    print("=" * 60)
    
    df = ensure_dataset(data_path)
    print(f"[DATA] Total Samples: {len(df)}")
    print(f"[DATA] Label Distribution:\n{df['label'].value_counts()}\n")
    
    # Preprocess
    print("[CLEAN] Normalizing and cleaning text with unified preprocessing...")
    df['clean_text'] = df['text'].apply(clean_text)
    
    # Filter out empty records after cleaning
    df = df[df['clean_text'].str.strip() != ""].reset_index(drop=True)
    
    X = df['clean_text']
    y = df['label'] # 'FAKE' or 'REAL'
    
    # Stratified Train-Test Split (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"[SPLIT] Training samples: {len(X_train)} | Test samples: {len(X_test)}")
    
    # Feature Extraction (Unigram + Bigram TF-IDF)
    print("[TF-IDF] Fitting TF-IDF Vectorizer (ngram_range=(1, 2), sublinear_tf=True)...")
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.85,
        sublinear_tf=True
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    print(f"[FEATURES] Vocabulary Size: {len(vectorizer.vocabulary_)} features")
    
    # Model Training (Logistic Regression with balanced weights)
    print("[TRAIN] Training Logistic Regression Classifier...")
    model = LogisticRegression(
        C=1.0,
        max_iter=1000,
        class_weight='balanced',
        random_state=42
    )
    model.fit(X_train_vec, y_train)
    
    # Evaluation
    print("\n" + "-" * 40)
    print("[EVAL] Evaluating Model Performance on Test Set")
    print("-" * 40)
    
    y_pred = model.predict(X_test_vec)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, pos_label='FAKE', zero_division=0)
    rec = recall_score(y_test, y_pred, pos_label='FAKE', zero_division=0)
    f1 = f1_score(y_test, y_pred, pos_label='FAKE', zero_division=0)
    cm = confusion_matrix(y_test, y_pred, labels=['REAL', 'FAKE'])
    
    print(f"Accuracy  : {acc * 100:.2f}%")
    print(f"Precision : {prec * 100:.2f}% (FAKE class)")
    print(f"Recall    : {rec * 100:.2f}% (FAKE class)")
    print(f"F1-Score  : {f1 * 100:.2f}% (FAKE class)")
    print(f"\nConfusion Matrix (Rows: Actual, Cols: Predicted):\n{cm}")
    print("\nDetailed Classification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    
    # Save Artifacts
    os.makedirs(output_dir, exist_ok=True)
    model_path = os.path.join(output_dir, "fake_news_model.pkl")
    vectorizer_path = os.path.join(output_dir, "tfidf_vectorizer.pkl")
    
    joblib.dump(model, model_path)
    joblib.dump(vectorizer, vectorizer_path)
    print(f"\n[SAVED] Model saved to: {model_path}")
    print(f"[SAVED] Vectorizer saved to: {vectorizer_path}")
    print("=" * 60)
    
    return {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1_score": f1,
        "confusion_matrix": cm
    }

if __name__ == "__main__":
    train_pipeline()
