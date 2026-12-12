"""
Unit and integration tests for predictor and analyzer services.
"""

import pytest
from app.services.predictor import NewsPredictor
from app.services.analyzer import analyze_linguistic_signals

def test_analyzer_sensational_signals():
    text = "SHOCKING! SECRET mind-control chips exposed by doctors inside Area 51!!!"
    signals, stats = analyze_linguistic_signals(text)
    
    signal_names = [s.name for s in signals]
    assert any("Sensational" in name for name in signal_names)
    assert any("Capitalization" in name or "Punctuation" in name for name in signal_names)
    assert stats.word_count > 5
    assert stats.punctuation_count >= 3

def test_predictor_loaded_and_predicts():
    predictor = NewsPredictor()
    if not predictor.is_ready:
        pytest.skip("Optional TF-IDF model artifact not present")
    
    # Test typical sensational fake pattern
    fake_sample = "SHOCKING! Leaked secret files prove government conspiracy to ban all cures!"
    result = predictor.predict(fake_sample)
    
    assert result.raw_text == fake_sample
    assert result.label in ["Likely Misleading", "Uncertain / Mixed Signals", "Likely Authentic Patterns"]
    assert 0.0 <= result.confidence <= 100.0
    assert result.stats is not None
    assert isinstance(result.influential_terms, list)
    assert result.timestamp is not None

def test_predictor_neutral_text():
    predictor = NewsPredictor()
    if not predictor.is_ready:
        pytest.skip("Optional TF-IDF model artifact not present")
    real_sample = "Scientists published peer-reviewed findings regarding solar energy efficiency."
    result = predictor.predict(real_sample)
    
    assert result.stats.word_count > 0
    assert result.raw_prediction in ["REAL", "FAKE", "UNCERTAIN"]
