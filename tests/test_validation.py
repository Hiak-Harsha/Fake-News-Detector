"""
Unit tests for input text validation.
"""

import pytest
from app.utils.validation import validate_input_text

def test_validation_empty_input():
    is_valid, status, msg = validate_input_text("")
    assert not is_valid
    assert status == "INVALID"
    
    is_valid, status, msg = validate_input_text("    ")
    assert not is_valid
    assert status == "INVALID"

def test_validation_short_input_warning():
    is_valid, status, msg = validate_input_text("Hello there")
    assert is_valid
    assert status == "WARNING"
    assert "short" in msg.lower()

def test_validation_valid_input():
    text = "The Federal Reserve announced an adjustment to interest rates following the monthly policy committee meeting."
    is_valid, status, msg = validate_input_text(text)
    assert is_valid
    assert status == "VALID"
    assert msg == ""

def test_validation_repetitive_characters():
    is_valid, status, msg = validate_input_text("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
    assert not is_valid
    assert status == "INVALID"
