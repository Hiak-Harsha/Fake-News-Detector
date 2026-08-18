# 🔍 TruthLens - AI Fake News Detector

TruthLens is an AI-powered fake news detection application built using Machine Learning (TF-IDF Vectorizer + Classifier) and an interactive Streamlit UI.

## 🚀 Features

- **Interactive Web Interface**: Clean, modern dark-themed UI built with Streamlit.
- **ML Detection Pipeline**: TF-IDF text vectorization with trained classification models.
- **Real-time Prediction**: Analyze news articles and headlines with confidence metrics and explainability cues.
- **Pre-trained Artifacts**: Ready-to-use models and vectorizers included.

## 📁 Project Structure

```
.
├── app.py                  # Streamlit web application
├── requirements.txt        # Python package dependencies
├── models/                 # Saved ML models & vectorizers
│   ├── fake_news_model.pkl
│   └── tfidf_vectorizer.pkl
├── src/                    # Training and data generation scripts
│   ├── data_generator.py
│   └── train.py
└── data/                   # Dataset directory
```

## 🛠️ Getting Started

### 1. Prerequisites
Ensure you have Python 3.9+ installed.

### 2. Installation

Clone this repository and navigate to the project root:
```bash
git clone <your-repo-url>
cd "Fake News Detector"
```

Create and activate a virtual environment:
```bash
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate
```

Install the dependencies:
```bash
pip install -r requirements.txt
```

### 3. Run the Application

Launch the Streamlit app:
```bash
streamlit run app.py
```

### 4. (Optional) Re-training the Model

To generate sample data and train a new model:
```bash
python src/data_generator.py
python src/train.py
```

## 📜 License

MIT License
