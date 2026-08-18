# 🗺️ TruthLens / Fake News Detector — Project Map (Stage 0)

## 1. Frontend
- **Where is the UI?**: Embedded directly inside [`app.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/app.py).
- **Which files contain HTML?**: [`app.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/app.py) (uses `st.markdown(..., unsafe_allow_html=True)` for header, subtitle, and result cards).
- **Which files contain CSS?**: [`app.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/app.py) (lines 14–102, injected via inline `<style>` blocks).
- **Which files contain JavaScript?**: None (pure Streamlit component rendering).

---

## 2. Backend & Runtime
- **What starts the application?**: Streamlit server CLI: `streamlit run app.py --server.headless true`.
- **What framework is used?**: Streamlit (Python web framework).
- **What endpoint receives the news?**: Streamlit event loop on button click: `if st.button("Analyze Article"):` in [`app.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/app.py#L139).

---

## 3. Machine Learning Pipeline
- **Where is training performed?**: [`src/train.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/src/train.py#L67-L123).
- **Where is preprocessing performed?**:
  - Training preprocessing: `clean_text()` in [`src/train.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/src/train.py#L14-L26).
  - Inference preprocessing: duplicate `clean_text()` in [`app.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/app.py#L118-L123).
- **Where is prediction performed?**: [`app.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/app.py#L150) (`model.predict(vectorized_input)[0]`).
- **Where is the model stored?**:
  - Classifier: [`models/fake_news_model.pkl`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/models/fake_news_model.pkl)
  - Vectorizer: [`models/tfidf_vectorizer.pkl`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/models/tfidf_vectorizer.pkl)

---

## 4. Data & Datasets
- **What dataset is used?**: Purely synthetic text generated via slot-filling templates.
- **Where does it come from?**: [`src/data_generator.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/src/data_generator.py#L6-L85) and internal generator in [`src/train.py`](file:///c:/Users/madha/Desktop/Fake%20News%20Detector/src/train.py#L28-L65).
- **How many samples?**:
  - `data_generator.py`: 5,000 samples (2,500 FAKE, 2,500 REAL) saved to `data/synthetic_news.csv`.
  - `train.py`: Generates 1,000 samples on-the-fly during training.
- **What are the labels?**: Binary classification: `["FAKE", "REAL"]`.

---

## 5. External APIs & Environment
- **Which APIs are used?**: None actively called in the current pipeline (although `duckduckgo-search` and `google-generativeai` are listed in `requirements.txt`, they are unused in the active codebase).
- **Where are API keys stored?**: No keys currently utilized or configured.

---

## 6. Current User Flow
```
1. User enters text into Streamlit textarea in app.py.
2. User clicks "Analyze Article".
3. clean_text() converts text to lowercase, strips URLs, punctuation, and mentions.
4. tfidf_vectorizer transforms cleaned text into a sparse TF-IDF matrix.
5. PassiveAggressiveClassifier outputs binary label ('FAKE' or 'REAL').
6. UI renders a high-contrast green "REAL NEWS" or red "FAKE NEWS" card with no explanation.
```

---

## 7. Current System Architecture Diagram

```
                ┌───────────────────────────────────┐
                │          User Interface           │
                │        Streamlit (app.py)         │
                └─────────────────┬─────────────────┘
                                  │ (Raw Text Input)
                                  ▼
                ┌───────────────────────────────────┐
                │        Regex Text Cleaning        │
                │       clean_text() in app.py      │
                └─────────────────┬─────────────────┘
                                  │ (Cleaned string)
                                  ▼
                ┌───────────────────────────────────┐
                │          TF-IDF Vectorizer        │
                │     models/tfidf_vectorizer.pkl   │
                └─────────────────┬─────────────────┘
                                  │ (Sparse 1xD vector)
                                  ▼
                ┌───────────────────────────────────┐
                │    PassiveAggressiveClassifier    │
                │     models/fake_news_model.pkl    │
                └─────────────────┬─────────────────┘
                                  │ (Binary 'FAKE' / 'REAL')
                                  ▼
                ┌───────────────────────────────────┐
                │          Binary UI Output         │
                │   🚨 FAKE NEWS  or  ✅ REAL NEWS   │
                └───────────────────────────────────┘
```

---

## 8. Critical Problems & Deficiencies Found

| Category | Problem Identified | Impact |
|---|---|---|
| **Conceptual** | Claims to be an *"Advanced Neural Fake News Detection Engine"* when it is a classical linear classifier on unigrams. | Misleads users about model depth and true capabilities. |
| **Epistemological** | Presents binary `REAL` vs `FAKE` as if stylistic keywords establish historical factual truth. | False sense of certainty; cannot verify actual real-world facts. |
| **Data Quality** | Trained exclusively on template-based synthetic sentences (e.g. "SHOCKING! President Smith..."). | Model memorizes trivial keyword associations (e.g. `shocking` = fake, `infrastructure` = real) and suffers extreme generalization failure on genuine news. |
| **Explainability** | Zero feature attribution, coefficient analysis, or linguistic metrics shown to the user. | User cannot see *why* the model made its prediction. |
| **Architecture** | Spaghetti coupling: UI, CSS, model loading, preprocessing, and inference are all packed in `app.py`. | Unmaintainable, un-testable in isolation, violates single responsibility principle. |
| **Code Duplication** | `clean_text()` is copy-pasted in both `app.py` and `src/train.py` with slight differences (stopwords removed in training, but NOT in `app.py`!). | **Training-serving skew**: Model trains on stopword-filtered tokens but receives stopwords during inference. |
| **Model Deprecation** | `PassiveAggressiveClassifier` lacks calibrated probabilistic output and is unsuited for calibrated risk scoring. | Inability to provide true calibrated probabilities or signal strength. |
| **Verification Flow** | No claim decomposition, no external source search, no evidence comparison. | The user has nowhere to go after receiving a prediction. |
| **Session UX** | No analysis history, no export, no comparison between multiple drafts. | Single-shot stateless experience. |
| **Software Quality** | Zero automated unit or integration tests; paths rely on working directory. | Fragile runtime, high regression risk. |
