"""
TruthLens - AI-Assisted News Verification & Linguistic Screening System
A modular Streamlit application for transparent, explainable news analysis.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
import pandas as pd
from datetime import datetime

from app.services.predictor import NewsPredictor
from app.utils.validation import validate_input_text
from app.models.schemas import AnalysisResult

# -----------------------------------------------------------------------------
# 1. Page Configuration & Custom Theming
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="TruthLens | AI News Screening",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for rich aesthetics and clean hierarchy
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }
    
    /* Header Branding */
    .brand-title {
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
        background: linear-gradient(135deg, #60a5fa 0%, #c084fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .brand-tagline {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    
    /* Cards & Containers */
    .hero-card {
        padding: 1.75rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.08);
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(10px);
    }
    
    .card-high-risk {
        border-left: 6px solid #ef4444;
        background: rgba(239, 68, 68, 0.08);
    }
    
    .card-moderate-risk {
        border-left: 6px solid #f59e0b;
        background: rgba(245, 158, 11, 0.08);
    }
    
    .card-low-risk {
        border-left: 6px solid #10b981;
        background: rgba(16, 185, 129, 0.08);
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.35rem 0.85rem;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .badge-high-risk { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }
    .badge-moderate-risk { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .badge-low-risk { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }
    
    .signal-item {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.65rem;
    }
    
    .stat-pill {
        background: #1e293b;
        border-radius: 8px;
        padding: 0.6rem 0.8rem;
        text-align: center;
        border: 1px solid #334155;
    }
    
    .stat-val { font-size: 1.25rem; font-weight: 700; color: #f8fafc; }
    .stat-lbl { font-size: 0.75rem; color: #94a3b8; text-transform: uppercase; }
    
    .disclaimer-box {
        background: rgba(59, 130, 246, 0.08);
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        color: #93c5fd;
        font-size: 0.9rem;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. State & Predictor Initialization
# -----------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

@st.cache_resource
def get_predictor():
    predictor = NewsPredictor()
    return predictor

predictor = get_predictor()

# -----------------------------------------------------------------------------
# 3. Header
# -----------------------------------------------------------------------------
st.markdown("<div class='brand-title'>🛡️ TruthLens AI</div>", unsafe_allow_html=True)
st.markdown("<div class='brand-tagline'>AI-Assisted News Screening & Explainable Verification System</div>", unsafe_allow_html=True)

if not predictor.is_ready:
    st.error("⚠️ Model artifacts missing! Please run `python ml/train.py` to train and build the pipeline.")
    st.stop()

# -----------------------------------------------------------------------------
# 4. Navigation Tabs
# -----------------------------------------------------------------------------
tab_analyze, tab_history, tab_about = st.tabs([
    "🔍 Analyze & Screen",
    f"📜 Session History ({len(st.session_state.history)})",
    "ℹ️ How It Works & Limitations"
])

# =============================================================================
# TAB 1: ANALYZE & SCREEN
# =============================================================================
with tab_analyze:
    st.markdown("### Paste News Article or Headline")
    
    # Preset sample selector for quick demoing
    sample_col1, sample_col2, sample_col3 = st.columns([1, 1, 2])
    with sample_col1:
        if st.button("📋 Load Sensational Sample", use_container_width=True):
            st.session_state.input_text_val = (
                "SHOCKING! SECRET mind-control chemicals exposed inside municipal water supply by anonymous whistleblowers! "
                "Doctors and government officials are desperate to keep this banned video hidden from the public. "
                "Share before it gets censored completely!!!"
            )
    with sample_col2:
        if st.button("📰 Load Standard Report Sample", use_container_width=True):
            st.session_state.input_text_val = (
                "Scientists at the International Renewable Energy Consortium published a peer-reviewed report today "
                "demonstrating a 14% improvement in photovoltaic efficiency using perovskite tandem cells. "
                "The findings were confirmed across three independent university laboratory trials."
            )
            
    # Text input area
    default_text = st.session_state.get("input_text_val", "")
    input_text = st.text_area(
        "Article Content",
        value=default_text,
        height=180,
        placeholder="Paste full article text, claims, or headlines to evaluate linguistic deception signals...",
        label_visibility="collapsed"
    )
    
    col_btn, col_clear = st.columns([4, 1])
    with col_btn:
        analyze_clicked = st.button("🚀 Analyze Article Signals", type="primary", use_container_width=True)
    with col_clear:
        if st.button("🧹 Clear", use_container_width=True):
            st.session_state.input_text_val = ""
            st.rerun()

    # Process submission
    if analyze_clicked:
        is_valid, val_status, val_msg = validate_input_text(input_text)
        
        if not is_valid:
            st.error(f"❌ {val_msg}")
        else:
            if val_status == "WARNING":
                st.warning(f"⚠️ {val_msg}")
                
            with st.spinner("Analyzing linguistic patterns, stylistic intensity, and model signals..."):
                result: AnalysisResult = predictor.predict(input_text)
                
                # Add to session history
                st.session_state.history.insert(0, result)
                st.session_state.current_result = result

    # Display Result
    if "current_result" in st.session_state:
        res: AnalysisResult = st.session_state.current_result
        
        risk_class = (
            "card-high-risk" if res.signal_strength == "High Risk"
            else "card-moderate-risk" if res.signal_strength == "Moderate Risk"
            else "card-low-risk"
        )
        badge_class = (
            "badge-high-risk" if res.signal_strength == "High Risk"
            else "badge-moderate-risk" if res.signal_strength == "Moderate Risk"
            else "badge-low-risk"
        )
        
        # Hero Assessment Card
        st.markdown(f"""
        <div class="hero-card {risk_class}">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.75rem;">
                <span class="status-badge {badge_class}">{res.signal_strength}</span>
                <span style="color: #94a3b8; font-size: 0.85rem;">Analysis Timestamp: {res.timestamp}</span>
            </div>
            <h2 style="margin: 0; color: #f8fafc; font-size: 1.8rem; font-weight: 700;">{res.label}</h2>
            <p style="color: #cbd5e1; margin-top: 0.5rem; font-size: 1.05rem; line-height: 1.5;">
                Model Signal Index: <strong>{res.confidence}%</strong> match to deceptive style patterns.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Detailed Breakdown in 2 Columns
        col_left, col_right = st.columns([1, 1], gap="large")
        
        with col_left:
            st.markdown("#### 🔍 Linguistic & Stylistic Signals")
            
            if res.signals:
                for sig in res.signals:
                    sev_color = "#f87171" if sig.severity == "High" else "#fbbf24" if sig.severity == "Medium" else "#38bdf8"
                    st.markdown(f"""
                    <div class="signal-item">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 0.25rem;">
                            <strong style="color: #f1f5f9;">{sig.name}</strong>
                            <span style="color: {sev_color}; font-size: 0.8rem; font-weight: 600;">{sig.severity.upper()}</span>
                        </div>
                        <div style="color: #94a3b8; font-size: 0.85rem; margin-bottom: 0.35rem;">{sig.description}</div>
                        <div style="color: #e2e8f0; font-size: 0.82rem; font-family: monospace;">{sig.detail}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("✅ No elevated sensationalism or aggressive punctuation patterns detected.")
                
            # Text Statistics Grid
            if res.stats:
                st.markdown("#### 📊 Text Metrics")
                s1, s2, s3, s4 = st.columns(4)
                with s1:
                    st.markdown(f"<div class='stat-pill'><div class='stat-val'>{res.stats.word_count}</div><div class='stat-lbl'>Words</div></div>", unsafe_allow_html=True)
                with s2:
                    st.markdown(f"<div class='stat-pill'><div class='stat-val'>{res.stats.sentence_count}</div><div class='stat-lbl'>Sentences</div></div>", unsafe_allow_html=True)
                with s3:
                    st.markdown(f"<div class='stat-pill'><div class='stat-val'>{res.stats.avg_sentence_len}</div><div class='stat-lbl'>Words/Sent</div></div>", unsafe_allow_html=True)
                with s4:
                    st.markdown(f"<div class='stat-pill'><div class='stat-val'>{res.stats.uppercase_ratio}%</div><div class='stat-lbl'>Caps</div></div>", unsafe_allow_html=True)

        with col_right:
            st.markdown("#### 🧠 Model Key Influential Terms")
            st.caption("Words and bigrams in your text that most strongly shifted the classifier's prediction.")
            
            if res.influential_terms:
                term_data = []
                for t in res.influential_terms:
                    term_data.append({
                        "Term": t["term"],
                        "Signal Direction": t["direction"],
                        "Feature Impact": t["impact"]
                    })
                st.dataframe(pd.DataFrame(term_data), use_container_width=True, hide_index=True)
            else:
                st.info("No single high-coefficient vocabulary features dominated this text.")
                
            # Verification Next Steps Checklist
            st.markdown("#### 📋 Recommended Verification Checklist")
            st.markdown("""
            - [ ] **Check Primary Sources**: Is this confirmed by the named agency, institution, or peer-reviewed journal?
            - [ ] **Cross-Check Independent Outlets**: Are at least 2 credible, independent publications reporting the same facts?
            - [ ] **Inspect Author & Domain**: Is the author named? Check domain registration and about page.
            - [ ] **Search Fact-Checkers**: Search [Snopes](https://www.snopes.com), [FactCheck.org](https://www.factcheck.org), or [PolitiFact](https://www.politifact.com).
            """)
            
        # Epistemic limitation callout
        st.markdown("""
        <div class="disclaimer-box">
            💡 <strong>Verification Notice:</strong> TruthLens evaluates stylistic patterns and statistical vocabulary distribution. 
            A "Likely Authentic" score does not prove real-world factual truth, and a "Likely Misleading" score indicates stylistic similarity 
            to clickbait/conspiracy templates. Always verify claims through independent primary reporting.
        </div>
        """, unsafe_allow_html=True)

# =============================================================================
# TAB 2: HISTORY
# =============================================================================
with tab_history:
    st.markdown("### 📜 Session Analysis History")
    
    if not st.session_state.history:
        st.info("No articles analyzed in this session yet. Run an analysis on the Analyze tab to see past records.")
    else:
        if st.button("🗑️ Clear Session History"):
            st.session_state.history = []
            if "current_result" in st.session_state:
                del st.session_state.current_result
            st.rerun()
            
        for i, item in enumerate(st.session_state.history):
            with st.expander(f"#{i+1} [{item.timestamp}] {item.label} — {item.confidence}% ({item.raw_text[:60]}...)"):
                st.write(f"**Full Input Text:**\n\n> {item.raw_text}")
                st.write(f"**Cleaned Normalized Tokens:** `{item.clean_text}`")
                st.write(f"**Risk Level:** {item.signal_strength} | **Calibrated Probability:** {item.confidence}%")
                if item.signals:
                    st.write("**Signals Detected:**")
                    for s in item.signals:
                        st.write(f"- **{s.name}** ({s.severity}): {s.detail}")

# =============================================================================
# TAB 3: HOW IT WORKS & LIMITATIONS
# =============================================================================
with tab_about:
    st.markdown("### 💡 Understanding TruthLens Architecture & Epistemology")
    
    st.markdown("""
    #### 1. The Core Philosophy
    > **TruthLens is an AI-assisted linguistic screening system, not an infallible truth engine.**
    
    Classical NLP models analyze **surface text characteristics** (vocabulary distribution, n-gram patterns, formatting intensity). 
    They cannot access real-time real-world ground truth facts without multi-source web retrieval.
    
    ---
    
    #### 2. The Multi-Layer Analysis Pipeline
    
    ```text
    User Input Text
         │
         ├──► Input Validation (Length boundaries, empty checks, gibberish filter)
         │
         ├──► Unified Preprocessing (URL/mention stripping, case folding, stopword policy)
         │
         ├──► Surface Stylistic Analyzer (Capitalization ratio, punctuation intensity, clickbait lexicon)
         │
         ├──► TF-IDF Feature Extraction (Unigram + Bigram sparse vectors with sublinear scaling)
         │
         ├──► Calibrated Logistic Regression (Class-balanced probabilistic scoring)
         │
         └──► Explainability Engine (Feature coefficient attribution & actionable verification checklist)
    ```
    
    ---
    
    #### 3. Key Upgrades Over Beginner Prototypes
    - **No Training-Serving Skew**: Shared preprocessing pipeline between training and runtime inference.
    - **Calibrated Scoring**: Logistic Regression provides true probabilistic boundaries rather than arbitrary binary decisions.
    - **Unigram + Bigram Context**: Model captures phrase structures (`"secret plot"`, `"peer reviewed"`).
    - **Feature Attribution**: Users can inspect which exact words influenced the model's prediction.
    - **Automated Test Coverage**: Comprehensive unit & integration tests covering preprocessing, validation, and prediction.
    """)
