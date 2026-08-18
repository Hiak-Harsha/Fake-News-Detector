# 🛡️ TruthLens — AI-Assisted News Verification & Screening System

TruthLens is a transparent, explainable news screening and linguistic verification application. It combines calibrated Machine Learning (TF-IDF unigram+bigram + Logistic Regression) with surface stylistic analysis, feature attribution, and structured fact-checking guidance.

> **Epistemic Note**: TruthLens evaluates learned textual deception signals and stylistic markers. It is an assistive screening filter, not an infallible real-world truth engine.

---

## ✨ Features

- **Multi-Signal Screening**:
  - **Calibrated Classifier**: Logistic Regression with balanced class weighting and calibrated risk scoring.
  - **Unigram + Bigram TF-IDF**: Captures key phrases and bigram collocations (`"secret plot"`, `"peer reviewed"`).
  - **Stylistic & Emotion Signals**: Quantifies capitalization ratio, aggressive punctuation, and sensational vocabulary.
  - **Text Metrics**: Word count, sentence counts, average sentence length.
- **Explainability & Attribution**:
  - Inspects model coefficients directly to display the exact terms that influenced the prediction.
- **Session History**:
  - Review and compare past analyses within the session.
- **Actionable Verification Checklist**:
  - Step-by-step guidance on checking primary sources, author credentials, and fact-checking registries.
- **Automated Test Suite**:
  - Comprehensive unit and integration test coverage with `pytest`.

---

## 📁 Architecture & Project Structure

```text
Fake-News-Detector/
├── app/                        # Application core
│   ├── models/
│   │   └── schemas.py          # Data classes (AnalysisResult, LinguisticSignal, etc.)
│   ├── services/
│   │   ├── analyzer.py         # Linguistic and stylistic feature extraction
│   │   └── predictor.py        # ML inference, loading, and feature attribution
│   └── utils/
│       └── validation.py       # Input boundaries and sanitization
├── ml/                         # Machine learning pipeline
│   ├── preprocessing.py        # Single source of truth for text normalization
│   ├── train.py                # Stratified training pipeline & metrics
│   └── evaluate.py             # Standalone model evaluation utility
├── models/                     # Saved model artifacts
│   ├── fake_news_model.pkl
│   └── tfidf_vectorizer.pkl
├── tests/                      # Automated test suite
│   ├── test_preprocessing.py
│   ├── test_validation.py
│   └── test_predictor.py
├── data/                       # Datasets
├── app.py                      # Modern Streamlit multi-tab user interface
├── requirements.txt            # Dependency specification
└── PROJECT_MAP.md              # Architectural audit & system map
```

---

## 🚀 Getting Started

### 1. Installation

Clone the repository and set up a virtual environment:
```bash
git clone https://github.com/Hiak-Harsha/Fake-News-Detector.git
cd Fake-News-Detector

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Automated Tests
```bash
python -m pytest -v tests/
```

### 3. (Optional) Retrain the Model
```bash
python ml/train.py
```

### 4. Launch the Web Application
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🧪 Testing Coverage

The test suite validates:
1. **Preprocessing**: Normalization, case folding, URL removal, mention stripping, and stopword policy.
2. **Validation**: Empty input handling, length limits, repetitive character filters, and short-text warnings.
3. **Inference & Explainability**: Model readiness, risk scoring, and top influential term extraction.

---

## 📜 License

MIT License
