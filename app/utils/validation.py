"""
Input Validation and Sanitization for TruthLens.
"""

from typing import Tuple, Optional

MIN_CHAR_COUNT = 15
MIN_WORD_COUNT = 3
MAX_CHAR_COUNT = 50000

def validate_input_text(text: Optional[str]) -> Tuple[bool, str, str]:
    """
    Validates user submitted text before passing to the NLP pipeline.
    
    Args:
        text (str): Input text from user.
        
    Returns:
        Tuple[bool, str, str]: (is_valid, validation_status, warning_or_error_message)
        where validation_status can be 'VALID', 'WARNING', or 'INVALID'.
    """
    if text is None or not text.strip():
        return False, "INVALID", "Input is empty. Please enter or paste article text to analyze."
    
    stripped = text.strip()
    char_len = len(stripped)
    words = stripped.split()
    word_len = len(words)
    
    if char_len > MAX_CHAR_COUNT:
        return False, "INVALID", f"Article exceeds maximum allowed length ({MAX_CHAR_COUNT:,} characters). Please provide a concise excerpt."
    
    # Check for excessive character repetition (e.g. "aaaaaaa", "!!!!!!!")
    if len(set(stripped.replace(" ", ""))) < 3 and char_len > 10:
        return False, "INVALID", "Input lacks diverse characters. Please provide meaningful natural language text."

    if word_len < MIN_WORD_COUNT or char_len < MIN_CHAR_COUNT:
        return True, "WARNING", "Input is very short. Detection accuracy is substantially higher on complete headlines or full article paragraphs."
        
    return True, "VALID", ""
