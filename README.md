# 🛡️ VERIDIAN — AI Information Verification & Intelligence Workstation

> **"Evidence, traced. Information, understood."**  
> *Trace the claim. Find the evidence.*

VERIDIAN is an AI information verification and research intelligence workstation designed to decompose complex text into isolated atomic claims, discover and categorize institutional publisher tiers, detect circular wire syndication, retrieve multi-provider evidence from authoritative registries, perform semantic stance reasoning, and generate citation-grounded intelligence reports.

---

## 🏛️ System Architecture

```text
                                 ┌─────────────────────────────────┐
                                 │    VERIDIAN Workstation UI      │
                                 │    (Next.js 16 + Tailwind CSS)  │
                                 └───────────────┬─────────────────┘
                                                 │ 
                         POST /api/v1/investigations │ GET /api/v1/investigations/{id}/events (SSE)
                                                 ▼
                                 ┌─────────────────────────────────┐
                                 │     FastAPI Ingestion Server    │
                                 │   & Asynchronous Job Manager    │
                                 └───────────────┬─────────────────┘
                                                 │
                        ┌────────────────────────┴────────────────────────┐
                        ▼                                                 ▼
             ┌─────────────────────┐                           ┌─────────────────────┐
             │ Modality & Ingest   │                           │ Linguistic Signals  │
             │ (Claim / Doc / URL) │                           │ & Framing Screening │
             └──────────┬──────────┘                           └──────────┬──────────┘
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Atomic Proposition  │                                      │
             │ & Claim Decomposer  │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Multi-Provider      │                                      │
             │ Evidence Retrieval  │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Semantic NLI &      │                                      │
             │ Stance Classifier   │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Provenance Graph &  │                                      │
             │ Independence Engine │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Counter-Evidence &  │                                      │
             │ Adversarial Reasoner│                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Grounded Synthesis, │                                      │
             │ Timeline & Citations│                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        └────────────────────────┬────────────────────────┘
                                                 │
                                                 ▼
                                 ┌─────────────────────────────────┐
                                 │ Complete Investigation Report   │
                                 │ (Stored & Streamed via SSE)     │
                                 └─────────────────────────────────┘
```

---

## 📁 Repository Structure

```text
VERIDIAN/
├── frontend/                   # Next.js 16 (App Router) + TypeScript + Tailwind Workstation
│   ├── src/
│   │   ├── app/                # App Router (page.tsx, layout.tsx, globals.css)
│   │   ├── components/         # Modular Investigation Components
│   │   │   ├── Navbar.tsx
│   │   │   └── investigation/  # InputComposer, ClaimMatrix, GroundedSynthesis, SourcePanel, HistoryFeed
│   │   ├── lib/                # API client with SSE support (lib/api.ts)
│   │   └── types/              # Rich domain TypeScript types (investigation.ts)
│   ├── package.json
│   └── tsconfig.json
├── main.py                     # FastAPI application entry point
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── routes.py       # REST & SSE endpoints (/api/v1/investigations, /events, /challenge)
│   ├── models/
│   │   ├── entities.py         # Domain models (AtomicClaim, SourceEntity, EvidenceItem, TimelineEvent)
│   │   └── schemas.py          # Surface screening schemas
│   ├── services/
│   │   ├── pipeline.py         # Master InvestigationPipeline orchestrator with async SSE telemetry
│   │   ├── investigation_repo.py # In-memory store & event pub/sub
│   │   ├── claim_extractor.py  # Atomic proposition extraction
│   │   ├── url_extractor.py    # Webpage parser with SSRF protection
│   │   ├── evidence_retriever.py # Multi-provider search retriever
│   │   ├── source_resolver.py  # Syndication detection, Source Independence Score, & Provenance
│   │   ├── nli_reasoner.py     # Claim-evidence stance classification
│   │   ├── synthesizer.py      # Grounded summary with bracketed citations
│   │   └── analyzer.py         # Surface linguistic feature analyzer
│   └── utils/
│       └── validation.py       # Input boundaries and sanitization
├── legacy/                     # Archived prototypes (legacy/app.py)
├── tests/                      # Full test suite (23 unit & integration tests)
└── requirements.txt            # Python dependencies
```

---

## 🚀 Getting Started

### 1. Backend Setup (FastAPI)

```bash
# Create and activate Python virtual environment
python -m venv venv
.\venv\Scripts\activate

# Install backend dependencies
pip install -r requirements.txt

# Run full backend test suite (23 passing tests)
python -m pytest -v tests/

# Launch FastAPI backend server
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
- **API Documentation (Swagger UI)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check**: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)

### 2. Frontend Workstation Setup (Next.js)

```bash
cd frontend

# Install Node dependencies
npm install

# Start Next.js development server
npm run dev
```
Open **[http://localhost:3000](http://localhost:3000)** in your browser to access the VERIDIAN Research Workstation.

---

## 🧪 Epistemological Taxonomy

| Status | Definition |
|---|---|
| `SUPPORTED` | Authoritative, primary, or multi-outlet evidence corroborates the statement. |
| `LIKELY_SUPPORTED` | Strong indirect or majority consensus reporting. |
| `MIXED` | Conflicting or disputed assertions across reputable outlets. |
| `UNSUPPORTED` | No credible corroborating evidence discovered. |
| `CONTRADICTED` | Directly refuted by primary, peer-reviewed, or fact-checking records. |
| `OUTDATED` | Previously factual, but superseded by subsequent events or corrections. |
| `UNVERIFIABLE` | Speculative, private, or epistemically untestable claim. |
| `DEVELOPING` | Ongoing breaking event with evolving facts. |
| `MISCONTEXTUALIZED` | Accurate quote or statistic placed in misleading context. |
| `OPINION` | Subjective belief or normative statement rather than empirical proposition. |

---

## 📜 License

MIT License
