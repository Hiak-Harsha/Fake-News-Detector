"""
Data schemas and result models for TruthLens verification.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class LinguisticSignal:
    name: str
    severity: str  # 'Low', 'Medium', 'High'
    description: str
    detail: str

@dataclass
class TextStatistics:
    char_count: int
    word_count: int
    sentence_count: int
    avg_sentence_len: float
    uppercase_ratio: float
    punctuation_count: int

@dataclass
class AnalysisResult:
    raw_text: str
    clean_text: str
    label: str  # 'Likely Misleading' | 'Uncertain / Mixed' | 'Likely Authentic Patterns'
    raw_prediction: str  # 'FAKE' | 'REAL'
    confidence: float  # 0.0 to 1.0 (calibrated probability)
    signal_strength: str  # 'High Risk' | 'Moderate Risk' | 'Low Risk'
    influential_terms: List[Dict[str, Any]] = field(default_factory=list)
    signals: List[LinguisticSignal] = field(default_factory=list)
    stats: Optional[TextStatistics] = None
    timestamp: Optional[str] = None
