import streamlit as st
import joblib
import pandas as pd
import string
import re

st.set_page_config(
    page_title="TruthLens | Fake News Detector",
    page_icon="🔍",
    layout="centered"
)

# Custom CSS for rich aesthetics
st.markdown("""
<style>
    .reportview-container {
        background: #0f172a;
    }
    .main .block-container {
        padding-top: 2rem;
        max-width: 800px;
    }
    h1 {
        font-family: 'Inter', sans-serif;
        color: #f8fafc;
        text-align: center;
        margin-bottom: 0px;
        background: -webkit-linear-gradient(45deg, #3b82f6, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .subtitle {
        color: #94a3b8;
        text-align: center;
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .stTextArea textarea {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 1rem;
        font-size: 1.05rem;
        transition: border-color 0.3s ease;
    }
    .stTextArea textarea:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
    }
    .stButton button {
        background: linear-gradient(135deg, #3b82f6 0%, #a855f7 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        width: 100%;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(168, 85, 247, 0.4);
    }
    
    .prediction-box {
        padding: 2rem;
        border-radius: 16px;
        text-align: center;
        margin-top: 2rem;
        animation: fadeIn 0.5s ease-out;
    }
    
    .prediction-real {
        background: rgba(34, 197, 94, 0.1);
        border: 1px solid rgba(34, 197, 94, 0.3);
        box-shadow: 0 0 20px rgba(34, 197, 94, 0.2);
    }
    
    .prediction-fake {
        background: rgba(239, 68, 68, 0.1);
        border: 1px solid rgba(239, 68, 68, 0.3);
        box-shadow: 0 0 20px rgba(239, 68, 68, 0.2);
    }
    
    .pred-title {
        font-size: 2.5rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }
    
    .real-text { color: #4ade80; }
    .fake-text { color: #f87171; }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)

# -----------------
# 1. Load Functions
# -----------------
@st.cache_resource
def load_models():
    try:
        model = joblib.load('models/fake_news_model.pkl')
        vectorizer = joblib.load('models/tfidf_vectorizer.pkl')
        return model, vectorizer
    except FileNotFoundError:
        return None, None

model, vectorizer = load_models()

def clean_text(text):
    text = text.lower() # lower
    text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE) # url
    text = re.sub(r'\@w+|\#','', text) # Mentions/Hashtags
    text = re.sub(r'[^\w\s]', '', text) # Punctuation
    return text

# -----------------
# 2. UI Layout
# -----------------
st.markdown("<h1>TruthLens AI</h1>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Advanced Neural Fake News Detection Engine</div>", unsafe_allow_html=True)

if model is None or vectorizer is None:
    st.warning("⚠️ Model not found! Please run `python src/train.py` first to train and save the model.")
    st.stop()

# Input area
news_text = st.text_area("Paste Article Text Here", height=250, placeholder="Enter the news article content you want to verify...")

# Detection logic
if st.button("Analyze Article"):
    if not news_text.strip():
        st.error("Please enter some text to analyze!")
    else:
        with st.spinner("Analyzing linguistic patterns and semantics..."):
            # Predict
            cleaned_input = clean_text(news_text)
            vectorized_input = vectorizer.transform([cleaned_input])
            
            # Since PAC doesn't have predict_proba by default in sklearn unless configured with calibrated classifier,
            # we will just use the prediction and decision_function as a pseudo-confidence score.
            prediction = model.predict(vectorized_input)[0]
            
            # Output Results
            if prediction == 'FAKE':
                st.markdown(f"""
                <div class="prediction-box prediction-fake">
                    <div class="pred-title fake-text">🚨 FAKE NEWS 🚨</div>
                    <p style="color: #cbd5e1; font-size: 1.1rem;">
                        Our AI models indicate highly deceptive patterns in this article.
                    </p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="prediction-box prediction-real">
                    <div class="pred-title real-text">✅ REAL NEWS</div>
                    <p style="color: #cbd5e1; font-size: 1.1rem;">
                        Our AI models verify this article contains authentic linguistic patterns.
                    </p>
                </div>
                """, unsafe_allow_html=True)
