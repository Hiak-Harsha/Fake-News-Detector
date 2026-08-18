# 🛡️ TruthLens — AI Information Verification & Intelligence Workstation

TruthLens is an enterprise-grade AI information verification and intelligence workstation designed to understand factual assertions, decompose complex articles into atomic testable claims, trace source origins and duplicate wire syndication, retrieve multi-provider evidence from authoritative registries, perform semantic NLI comparison, and generate citation-grounded intelligence reports.

> **Epistemic Principle**: TruthLens rejects binary "Fake" vs "Real" heuristics. It investigates claims by combining natural language understanding, source tracing, multi-source evidence retrieval, semantic comparison, and grounded synthesis to demonstrate what the available public evidence currently supports.

---

## 🏛️ System Architecture

```text
                               ┌────────────────────────┐
                               │   Next.js Workstation  │
                               │  [Article | Claim|URL] │
                               └───────────┬────────────┘
                                           │ (HTTP REST / Async)
                                           ▼
                               ┌────────────────────────┐
                               │  FastAPI Core Server   │
                               │  & Ingestion Pipeline  │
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
                               │  Interactive Research  │
                               │   Workspace Dashboard  │
                               └────────────────────────┘
```

---

## 📁 Repository Structure

```text
Fake-News-Detector/
├── frontend/                   # Production Next.js 16 + TypeScript + Tailwind Workstation
│   ├── src/
│   │   ├── app/                # App Router (page.tsx, layout.tsx, globals.css)
│   │   ├── components/         # InvestigationInput, ClaimMatrix, GroundedReport, SourceIntelligence
│   │   ├── lib/                # API client (lib/api.ts)
│   │   └── types/              # Domain TypeScript types
│   ├── package.json
│   └── tsconfig.json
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
│   │   ├── url_extractor.py    # Webpage parser with SSRF protection
│   │   ├── evidence_retriever.py # Multi-provider evidence search
│   │   ├── source_resolver.py  # Syndication detection & Source Independence Score
│   │   ├── nli_reasoner.py     # Claim-evidence stance classification
│   │   ├── synthesizer.py      # Grounded summary with bracketed citations
│   │   ├── predictor.py        # ML screening baseline
│   │   └── analyzer.py         # Surface linguistic feature analyzer
│   └── utils/
│       └── validation.py       # Input boundaries and sanitization
├── ml/                         # Machine learning baseline
│   ├── preprocessing.py        # Centralized text cleaning
│   ├── train.py                # Logistic Regression with unigram+bigram TF-IDF
│   └── evaluate.py             # Evaluation & diagnostics
├── models/                     # Pickled baseline models
├── legacy/                     # Archived prototypes (legacy/app.py)
├── tests/                      # Full test suite (23 unit & integration tests)
└── requirements.txt            # Pinned Python dependencies
```

---

## 🚀 Getting Started

### 1. Setup Backend (FastAPI)

```bash
git clone https://github.com/Hiak-Harsha/Fake-News-Detector.git
cd Fake-News-Detector

# Create and activate Python virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt

# Run full backend test suite (23 passing tests)
python -m pytest -v tests/

# Launch FastAPI backend server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
- **API Documentation (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### 2. Setup & Launch Frontend (Next.js)

```bash
cd frontend

# Install Node dependencies
npm install

# Start Next.js development server
npm run dev
```
Open **[http://localhost:3000](http://localhost:3000)** in your browser to access the TruthLens Intelligence Workstation.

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
