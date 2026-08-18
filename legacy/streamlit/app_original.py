"""
Legacy Streamlit Prototype for TruthLens.
Moved from root app.py to legacy/ for baseline comparison.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
from datetime import datetime

from app.services.predictor import NewsPredictor
from app.utils.validation import validate_input_text
from app.models.schemas import AnalysisResult

st.set_page_config(
    page_title="TruthLens (Legacy Prototype)",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ TruthLens (Legacy Streamlit Prototype)")
st.info("Notice: The production interface has migrated to Next.js + FastAPI in `frontend/`. This Streamlit prototype is retained for historical baseline comparison.")
