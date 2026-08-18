"""
Linguistic and Stylistic Analyzer for VERIDIAN.
Extracts explainable stylistic cues, emotional intensity, and formatting metrics.
"""

import re
import string
from typing import List, Tuple
from app.models.schemas import LinguisticSignal, TextStatistics

SENSATIONAL_LEXICON = {
    "shocking", "unbelievable", "miracle", "secret", "exposed", "banned",
    "censored", "destroy", "terrifying", "coverup", "conspiracy", "cure",
    "hidden", "viral", "clones", "mind-control", "insider", "wake up",
    "mainstream media", "truth revealed", "they don't want you to know",
    "guaranteed", "simple trick", "doctors hate", "alien", "scam"
}

def analyze_linguistic_signals(text: str) -> Tuple[List[LinguisticSignal], TextStatistics]:
    """
    Analyzes surface linguistic markers, style signals, and punctuation metrics.
    """
    signals: List[LinguisticSignal] = []
    
    # 1. Calculate Basic Statistics
    words = text.split()
    word_count = len(words)
    char_count = len(text)
    
    # Sentence splitting
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    sentence_count = max(1, len(sentences))
    avg_sentence_len = word_count / sentence_count
    
    # Uppercase ratio (on alpha chars)
    alpha_chars = [c for c in text if c.isalpha()]
    total_alpha = len(alpha_chars)
    uppercase_chars = sum(1 for c in alpha_chars if c.isupper())
    uppercase_ratio = (uppercase_chars / total_alpha) if total_alpha > 0 else 0.0
    
    # Punctuation counts
    exclamations = text.count('!')
    questions = text.count('?')
    total_punct = sum(1 for c in text if c in string.punctuation)
    
    stats = TextStatistics(
        char_count=char_count,
        word_count=word_count,
        sentence_count=sentence_count,
        avg_sentence_len=round(avg_sentence_len, 1),
        uppercase_ratio=round(uppercase_ratio * 100, 1),
        punctuation_count=total_punct
    )
    
    # 2. Extract Signals
    if uppercase_ratio > 0.35 and total_alpha > 10:
        signals.append(LinguisticSignal(
            name="Excessive Capitalization",
            severity="High",
            description="High proportion of uppercase text often indicates shouting, urgency, or sensationalism.",
            detail=f"{stats.uppercase_ratio}% of characters are uppercase."
        ))
    elif uppercase_ratio > 0.18 and total_alpha > 15:
        signals.append(LinguisticSignal(
            name="Elevated Capitalization",
            severity="Medium",
            description="Noticeable uppercase emphasis across words or headlines.",
            detail=f"{stats.uppercase_ratio}% uppercase letters."
        ))
        
    if exclamations >= 3 or re.search(r'[!?]{2,}', text):
        signals.append(LinguisticSignal(
            name="Aggressive Punctuation",
            severity="High",
            description="Multiple exclamation/question marks create an artificial sense of shock or panic.",
            detail=f"{exclamations} exclamation marks detected."
        ))
    elif exclamations >= 1 or questions >= 2:
        signals.append(LinguisticSignal(
            name="Expressive Punctuation",
            severity="Low",
            description="Occasional emphatic punctuation.",
            detail=f"{exclamations} '!' and {questions} '?' found."
        ))
        
    lower_text = text.lower()
    found_sensational = [term for term in SENSATIONAL_LEXICON if term in lower_text]
    
    if len(found_sensational) >= 3:
        signals.append(LinguisticSignal(
            name="High Sensational Vocabulary",
            severity="High",
            description="Multiple clickbait/conspiracy buzzwords frequently present in deceptive media.",
            detail=f"Detected trigger terms: {', '.join(found_sensational[:5])}"
        ))
    elif len(found_sensational) >= 1:
        signals.append(LinguisticSignal(
            name="Sensational Keywords Present",
            severity="Medium",
            description="Presence of emotionally charged trigger words.",
            detail=f"Detected terms: {', '.join(found_sensational)}"
        ))
        
    if avg_sentence_len > 45:
        signals.append(LinguisticSignal(
            name="High Sentence Density",
            severity="Low",
            description="Very long sentences may indicate complex technical journalism or commentary.",
            detail=f"Average {stats.avg_sentence_len} words per sentence."
        ))
    elif avg_sentence_len < 6 and word_count >= 15:
        signals.append(LinguisticSignal(
            name="Staccato / Short Phrasing",
            severity="Low",
            description="Very short sentences typical of breaking alerts or rapid social posts.",
            detail=f"Average {stats.avg_sentence_len} words per sentence."
        ))
        
    return signals, stats

class LinguisticAnalyzer:
    """Wrapper class providing object-oriented analyzer interface."""
    def analyze(self, text: str) -> List[LinguisticSignal]:
        signals, _ = analyze_linguistic_signals(text)
        return signals

    def analyze_signals(self, text: str) -> List[LinguisticSignal]:
        signals, _ = analyze_linguistic_signals(text)
        return signals
