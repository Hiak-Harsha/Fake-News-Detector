"""
Legacy Surface Screening Service for VERIDIAN.
Loads baseline lexical models for surface framing analysis.
Note: This baseline model does NOT determine the primary investigation verdict.
"""

import os
from datetime import datetime
from typing import Optional, Tuple, List, Dict, Any
import joblib
import numpy as np

from legacy.ml.preprocessing import clean_text
from app.models.schemas import AnalysisResult
from app.services.analyzer import analyze_linguistic_signals

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_MODEL_PATH = os.path.join(BASE_DIR, "legacy", "models", "fake_news_model.pkl")
DEFAULT_VECTORIZER_PATH = os.path.join(BASE_DIR, "legacy", "models", "tfidf_vectorizer.pkl")

class NewsPredictor:
    """Service encapsulating baseline lexical screening."""
    
    def __init__(
        self,
        model_path: str = DEFAULT_MODEL_PATH,
        vectorizer_path: str = DEFAULT_VECTORIZER_PATH
    ):
        self.model_path = model_path
        self.vectorizer_path = vectorizer_path
        self.model = None
        self.vectorizer = None
        self.load_artifacts()

    def load_artifacts(self) -> bool:
        """Loads serialized model and vectorizer files."""
        if os.path.exists(self.model_path) and os.path.exists(self.vectorizer_path):
            try:
                self.model = joblib.load(self.model_path)
                self.vectorizer = joblib.load(self.vectorizer_path)
                return True
            except Exception as e:
                return False
        return False

    @property
    def is_ready(self) -> bool:
        return self.model is not None and self.vectorizer is not None

    def get_influential_terms(self, clean_input: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if not self.is_ready or not clean_input.strip():
            return []

        try:
            vec = self.vectorizer.transform([clean_input])
            feature_names = np.array(self.vectorizer.get_feature_names_out())
            
            non_zero_indices = vec.nonzero()[1]
            if len(non_zero_indices) == 0:
                return []
                
            classes = list(self.model.classes_)
            fake_index = classes.index('FAKE') if 'FAKE' in classes else 1
            
            if hasattr(self.model, "coef_"):
                coefs = self.model.coef_[0] if fake_index == 1 else -self.model.coef_[0]
            else:
                return []
                
            input_features = feature_names[non_zero_indices]
            input_weights = coefs[non_zero_indices]
            input_tfidf = vec.data
            
            impact = input_weights * input_tfidf
            
            results = []
            for feat, weight, imp in zip(input_features, input_weights, impact):
                direction = "Misleading Signal" if weight > 0 else "Authentic Signal"
                results.append({
                    "term": feat,
                    "weight": round(float(weight), 3),
                    "impact": round(float(imp), 3),
                    "direction": direction,
                    "absolute_impact": abs(float(imp))
                })
                
            results.sort(key=lambda x: x["absolute_impact"], reverse=True)
            return results[:top_k]
        except Exception:
            return []

    def predict(self, raw_text: str) -> AnalysisResult:
        if not self.is_ready:
            raise RuntimeError("Model or vectorizer is not loaded.")

        cleaned_text = clean_text(raw_text)
        signals, stats = analyze_linguistic_signals(raw_text)
        
        vec = self.vectorizer.transform([cleaned_text])
        classes = list(self.model.classes_)
        
        if hasattr(self.model, "predict_proba"):
            probs = self.model.predict_proba(vec)[0]
            fake_idx = classes.index('FAKE') if 'FAKE' in classes else 1
            fake_prob = float(probs[fake_idx])
        elif hasattr(self.model, "decision_function"):
            decision = float(self.model.decision_function(vec)[0])
            fake_prob = 1.0 / (1.0 + np.exp(-decision))
        else:
            raw_pred = self.model.predict(vec)[0]
            fake_prob = 0.9 if raw_pred == 'FAKE' else 0.1

        if fake_prob >= 0.65:
            label = "Likely Misleading"
            signal_strength = "High Risk"
            raw_prediction = "FAKE"
            confidence = fake_prob
        elif fake_prob >= 0.40:
            label = "Uncertain / Mixed Signals"
            signal_strength = "Moderate Risk"
            raw_prediction = "UNCERTAIN"
            confidence = fake_prob
        else:
            label = "Likely Authentic Patterns"
            signal_strength = "Low Risk"
            raw_prediction = "REAL"
            confidence = 1.0 - fake_prob

        influential_terms = self.get_influential_terms(cleaned_text, top_k=6)
        
        return AnalysisResult(
            raw_text=raw_text,
            clean_text=cleaned_text,
            label=label,
            raw_prediction=raw_prediction,
            confidence=round(confidence * 100, 1),
            signal_strength=signal_strength,
            influential_terms=influential_terms,
            signals=signals,
            stats=stats,
            timestamp=datetime.now().strftime("%b %d, %Y - %H:%M:%S")
        )
