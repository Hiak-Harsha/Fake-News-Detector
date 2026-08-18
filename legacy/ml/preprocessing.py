"""
Text Preprocessing Module for TruthLens.
Centralized text cleaning to ensure zero training-serving skew.
"""

import re
import string

# Standard English stopwords set to ensure deterministic, network-free execution
STOP_WORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've",
    "you'll", "you'd", 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his',
    'himself', 'she', "she's", 'her', 'hers', 'herself', 'it', "it's", 'its', 'itself',
    'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom',
    'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be',
    'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a',
    'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at',
    'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during',
    'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on',
    'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when',
    'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other',
    'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
    's', 't', 'can', 'will', 'just', 'don', "don't", 'should', "should've", 'now', 'd',
    'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't", 'didn',
    "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't",
    'isn', "isn't", 'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't",
    'shan', "shan't", 'shouldn', "shouldn't", 'wasn', "wasn't", 'weren', "weren't", 'won',
    "won't", 'wouldn', "wouldn't"
}

def clean_text(text: str, remove_stopwords: bool = True) -> str:
    """
    Standardize, clean, and normalize text for TF-IDF feature extraction.
    
    Args:
        text (str): Raw input text.
        remove_stopwords (bool): Whether to filter out standard stop words.
        
    Returns:
        str: Normalized clean text.
    """
    if not isinstance(text, str) or not text.strip():
        return ""
    
    # Lowercase
    cleaned = text.lower()
    
    # Strip URLs
    cleaned = re.sub(r'http\S+|www\S+|https\S+', ' ', cleaned, flags=re.MULTILINE)
    
    # Strip HTML tags
    cleaned = re.sub(r'<.*?>', ' ', cleaned)
    
    # Strip social mentions & hashtags
    cleaned = re.sub(r'[@#]\w+', ' ', cleaned)
    
    # Strip punctuation & numbers/special characters, preserving whitespace
    cleaned = re.sub(r'[^a-zA-Z\s]', ' ', cleaned)
    
    # Normalize whitespace
    words = cleaned.split()
    
    if remove_stopwords:
        words = [w for w in words if w not in STOP_WORDS and len(w) > 1]
    else:
        words = [w for w in words if len(w) > 1]
        
    return ' '.join(words)
