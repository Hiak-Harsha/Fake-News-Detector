# 🛡️ TruthLens — AI Information Verification & Intelligence Engine

TruthLens is a comprehensive AI verification system designed to understand factual assertions, decompose complex articles into atomic claims, trace source origins and duplicate syndication, retrieve multi-provider evidence, perform semantic NLI comparison, and generate citation-grounded intelligence reports.

> **Epistemic Principle**: TruthLens does not attempt to decide truth from surface text alone. It investigates claims by combining language understanding, source tracing, multi-source evidence retrieval, semantic comparison, and grounded synthesis to demonstrate what the available public evidence currently supports.

---

## 🏛️ System Architecture

```text
                               ┌────────────────────────┐
                               │       User Input       │
                               │ [Text | URL | Claim]   │
                               └───────────┬────────────┘
                                           │
                                           ▼
                               ┌────────────────────────┐
                               │  Input Ingestion &     │
                               │  Metadata Resolution   │
                               └───────────┬────────────┘
                                           │
                        ┌──────────────────┴──────────────────┐
                        ▼                                     ▼
             ┌─────────────────────┐               ┌─────────────────────┐
             │   Atomic Claim      │               │   Linguistic &      │
             │    Extraction       │               │   Style Screening   │
             └──────────┬──────────┘               └──────────┬──────────┘
                        │                                     │
                        ▼                                     │
             ┌─────────────────────┐                          │
             │   Source Tracing &  │                          │
             │  Provenance Engine  │                          │
             └──────────┬──────────┘                          │
                        │                                     │
                        ▼                                     │
             ┌─────────────────────┐                          │
             │ Multi-Source        │                          │
             │ Evidence Retrieval  │                          │
             │ (FactCheck / DDGS)  │                          │
             └──────────┬──────────┘                          │
                        │                                     │
                        ▼                                     │
             ┌─────────────────────┐                          │
             │ Semantic Matching & │                          │
             │    NLI Reasoner     │                          │
             └──────────┬──────────┘                          │
                        │                                     │
                        └──────────────────┬──────────────────┘
                                           │
                                           ▼
                               ┌────────────────────────┐
                               │  Grounded Synthesis &  │
                               │  Citation Validation   │
                               └───────────┬────────────┘
                                           │
                                           ▼
                               ┌────────────────────────┐
                               │  FastAPI REST Server   │
                               │  & Interactive UI      │
                               └────────────────────────┘
```

---

## 📁 Repository Structure

```text
Fake-News-Detector/
├── main.py                     # FastAPI application entry point
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── routes.py       # REST endpoints (/verify/text, /verify/claim, /verify/url)
│   ├── models/
│   │   ├── entities.py         # Domain models (AtomicClaim, SourceEntity, EvidenceItem, etc.)
│   │   └── schemas.py          # Surface screening schemas
│   ├── services/
│   │   ├── pipeline.py         # Master TruthLensPipeline orchestrator
│   │   ├── claim_extractor.py  # Atomic proposition extraction
│   │   ├── url_extractor.py    # Trafilatura & HTTP webpage parser
│   │   ├── evidence_retriever.py # Multi-provider evidence search
│   │   ├── source_resolver.py  # Syndication detection & Source Independence Score
│   │   ├── nli_reasoner.py     # Claim-evidence stance classification
│   │   ├── synthesizer.py      # Grounded summary with bracketed citations
│   │   ├── predictor.py        # ML screening baseline
│   │   └── analyzer.py         # Surface linguistic feature analyzer
│   └── utils/
│       └── validation.py       # Input boundaries and sanitization
├── ml/                         # Machine learning pipeline
│   ├── preprocessing.py        # Centralized text cleaning
│   ├── train.py                # Logistic Regression with unigram+bigram TF-IDF
│   └── evaluate.py             # Evaluation & diagnostics
├── models/                     # Pickled baseline models
├── tests/                      # Full test suite (23 unit & integration tests)
│   ├── test_api_routes.py
│   ├── test_claim_extractor.py
│   ├── test_entities.py
│   ├── test_pipeline.py
│   ├── test_predictor.py
│   ├── test_preprocessing.py
│   ├── test_source_resolver.py
│   └── test_validation.py
├── data/                       # Datasets
├── app.py                      # Interactive Streamlit UI
└── requirements.txt            # Pinned dependencies
```

---

## 🚀 Getting Started

### 1. Installation

```bash
git clone https://github.com/Hiak-Harsha/Fake-News-Detector.git
cd Fake-News-Detector

# Create virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Test Suite
```bash
python -m pytest -v tests/
```
*(All 23 unit and integration tests passing)*

### 3. Launch FastAPI Server
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
- **API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

#### Sample REST Query:
```bash
curl -X POST "http://localhost:8000/api/v1/verify/claim" \
     -H "Content-Type: application/json" \
     -d '{"claim": "Scientists confirmed gravitational waves detected from black hole merger."}'
```

### 4. Launch Streamlit Web UI
```bash
streamlit run app.py
```

---

## 🧪 Verification Status Taxonomy

| Status | Epistemological Definition |
|---|---|
| `SUPPORTED` | Authoritative, primary, or multi-outlet evidence corroborates the statement. |
| `LIKELY_SUPPORTED` | Strong indirect or majority consensus reporting. |
| `MIXED` | Conflicting or disputed assertions across reputable outlets. |
| `UNSUPPORTED` | No credible corroborating evidence discovered. |
| `CONTRADICTED` | Directly refuted by primary, peer-reviewed, or fact-checking records. |
| `OUTDATED` | Previously factual, but superseded by subsequent events or corrections. |
| `UNVERIFIABLE` | Speculative, private, or epistemically untestable claim. |
| `DEVELOPING` | Ongoing breaking event with evolving facts. |

---

## 📜 License

MIT License
