<div align="center">

# 🛡️ VERIDIAN
### AI Information Verification & Research Intelligence Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20v2.2-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%2016%20App%20Router-000000.svg?logo=next.js&logoColor=white)](https://nextjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6.svg?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.14-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![SQLAlchemy](https://img.shields.io/badge/Database-SQLAlchemy%202.0%20(SQLite%20%2F%20Postgres)-D71F00.svg?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Tests](https://img.shields.io/badge/Pytest-36%20Passed-brightgreen.svg?logo=pytest&logoColor=white)](https://docs.pytest.org)

**"Evidence, traced. Information, understood."**  
*Trace the claim. Find the evidence. Understand what the records actually support.*

[Quickstart](#-quickstart-guide) • [Architecture](#-system-architecture) • [Core Capabilities](#-core-capabilities) • [API Reference](#-api-endpoints) • [Taxonomy](#-epistemological-verification-taxonomy) • [License](#-license)

---

</div>

## 📌 Executive Overview

Traditional fake news detection systems rely on shallow text classification—treating truth as a binary label (`REAL` vs `FAKE`) based solely on sensationalist vocabulary. This approach inevitably fails on nuanced reporting, complex claims, recent events, and evolving scientific research.

**VERIDIAN** is an open-source **AI Information Verification & Research Intelligence Platform**. Rather than predicting a simplistic score, VERIDIAN acts as an automated investigative research workstation that decomposes compound documents into testable atomic claims, discovers institutional sources, clusters syndicated duplicate wire copy, retrieves multi-provider evidence, performs semantic stance reasoning, and synthesizes evidence-grounded reports with transparent citations.

### The 5 North Star Questions
1. **WHAT was claimed?** — Isolates discrete, testable factual propositions with subject, predicate, and temporal scope.
2. **WHO said it?** — Identifies reporting attributions and classifies institutional publisher tiers.
3. **WHERE did it come from?** — Traces information propagation to discover the earliest publication origin.
4. **WHAT evidence supports or contradicts it?** — Retrieves granular passages from news wires, government registries, and peer-reviewed journals to assess stance (`SUPPORTS`, `CONTRADICTS`, `QUALIFIES`, `OUTDATES`).
5. **WHAT can we responsibly say now?** — Synthesizes a grounded factual brief with bracketed citations, identifying open questions and missing primary records.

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
                                 │   FastAPI Async Job Dispatcher  │
                                 │   & Event Stream Broadcaster    │
                                 └───────────────┬─────────────────┘
                                                 │
                        ┌────────────────────────┴────────────────────────┐
                        ▼                                                 ▼
             ┌─────────────────────┐                           ┌─────────────────────┐
             │ Modality & Ingest   │                           │ Surface Screening   │
             │ (Text / URL / Doc)  │                           │ & Framing Signals   │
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
             │ Web Page Scraper &  │                                      │
             │ Passage Extractor   │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Semantic NLI &      │                                      │
             │ Stance Reasoner     │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Source Independence │                                      │
             │ & Provenance Graph  │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        ▼                                                 │
             ┌─────────────────────┐                                      │
             │ Grounded Synthesis  │                                      │
             │ & Citation Validate │                                      │
             └──────────┬──────────┘                                      │
                        │                                                 │
                        └────────────────────────┬────────────────────────┘
                                                 │
                                                 ▼
                                 ┌─────────────────────────────────┐
                                 │ Persistent Database Storage     │
                                 │ (SQLAlchemy 2.0 / SQLite / PG)  │
                                 └─────────────────────────────────┘
```

---

## ✨ Core Capabilities

### 1. Asynchronous Lifecycle & Live Server-Sent Events (SSE)
- **Instant Dispatch**: `POST /api/v1/investigations` creates a database record in `QUEUED` state and returns an investigation ID immediately (`<50ms`).
- **Real-Time Telemetry**: Pipeline execution milestones (`INGESTION_STARTED`, `CLAIM_EXTRACTION_COMPLETED`, `EVIDENCE_RETRIEVAL_COMPLETED`, `NLI_COMPLETED`, `PROVENANCE_COMPLETED`, `SYNTHESIS_COMPLETED`, `INVESTIGATION_COMPLETED`) stream live to the browser over genuine Server-Sent Events (`EventSource`).

### 2. Multi-Depth Investigation Modes
- **`Quick Check`**: Fast single-query search across top candidate snippets with rapid stance scoring and concise grounded synthesis.
- **`Deep Investigation`**: Multi-angle search queries, web page scraping, passage ranking, lexical source independence clustering, NLI stance reasoning, and grounded reporting.
- **`Forensic`**: Exhaustive query permutations, full web scraping, true chronological temporal sorting, complete circular syndication graph, citation validity validation, and adversarial counter-evidence audit.

### 3. Semantic Claim Decomposition
- Grammatically isolates factual assertions into structured atomic components (`subject`, `predicate`, `object_or_value`, `time_scope`, `attributed_to`).
- Detects nested attributions (*"According to the World Health Organization..."*) and filters out non-factual clickbait instructions (*"Share this before it's deleted"*).

### 4. Real Evidence Passage Extraction & Dense NLI
- Scrapes full web contents with `trafilatura` and segments documents into 2-3 sentence passages ranked by BM25 and lexical-semantic relevance.
- Evaluates explicit refutations (*"denied reports"*, *"no evidence that"*, *"debunked"*), corroboration markers, numerical agreements (*"14%"*), and contextual qualifiers (*"preliminary"*, *"outdated"*).

### 5. Temporal Origin & Source Independence
- Parses ISO and natural publication dates into standardized `datetime` objects to sort sources chronologically and identify the true **Earliest Discovered Origin**.
- Computes a **Source Independence Score** (0-100%) using Jaccard text clustering to differentiate genuine independent reporting from circular wire copy syndication.

### 6. Citation Validation & Epistemic Abstention
- Verifies lexical and entity alignment between the generated summary sentences and cited passages before attaching bracketed citations (`[1] Source Name`).
- When authoritative evidence is absent, VERIDIAN abstains from speculation and explicitly designates claims as `UNVERIFIABLE` with open questions.

### 7. Security Hardening
- **Hop-by-Hop SSRF Defense**: Custom redirect handler verifies destination IP on *every single redirect hop*, preventing 302 private subnet bypass attacks.
- **Document Parser**: Ingests `.pdf` (via `pypdf`), `.docx`, `.txt`, and `.md` files directly.
- **Strict CORS**: Explicit origin configuration preventing unauthorized cross-origin access.

---

## 🚀 Quickstart Guide

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** & **npm**

---

### Step 1: Backend Setup (FastAPI)

```bash
# Clone repository
git clone https://github.com/Hiak-Harsha/Fake-News-Detector.git
cd Fake-News-Detector

# Create and activate Python virtual environment
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install backend dependencies
pip install -r requirements.txt

# Run backend unit & integration tests (36 passing tests)
pytest -v tests/

# Launch FastAPI backend server
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

- **Backend API**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- **Interactive Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Endpoint**: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)

---

### Step 2: Frontend Setup (Next.js Workstation)

```bash
cd frontend

# Install Node dependencies
npm install

# Start Next.js development server with Turbopack
npm run dev
```

- **Workstation UI**: Open **[http://localhost:3000](http://localhost:3000)** in your browser.

---

## 📡 API Endpoints

### Investigation Management

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/investigations` | Asynchronously dispatches an investigation; returns `investigation_id` immediately. |
| `POST` | `/api/v1/investigations/upload` | Ingests a document (`.pdf`, `.txt`, `.md`), extracts text, and queues investigation. |
| `GET` | `/api/v1/investigations/{id}/events` | **Server-Sent Events (SSE)** live milestone stream. |
| `GET` | `/api/v1/investigations/{id}` | Retrieves the complete finalized investigation report. |
| `GET` | `/api/v1/investigations/{id}/status` | Returns execution status (`QUEUED`, `PROCESSING`, `COMPLETED`, `FAILED`). |
| `GET` | `/api/v1/investigations` | Returns recent investigation archive reports. |
| `POST` | `/api/v1/investigations/{id}/challenge` | Runs adversarial counter-evidence search challenging existing findings. |
| `GET` | `/api/v1/health` | Service health and pipeline readiness probe. |

#### Example: Async Investigation Dispatch
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/investigations" \
     -H "Content-Type: application/json" \
     -d '{
       "input_text": "Scientists at the International Renewable Energy Consortium confirmed a 14% efficiency increase in solar photovoltaic cells.",
       "input_type": "AUTO",
       "depth_mode": "DEEP"
     }'
```

**Response (<50ms):**
```json
{
  "investigation_id": "inv_a84ef290c1",
  "status": "QUEUED",
  "message": "Investigation dispatched. Subscribe to /api/v1/investigations/{id}/events for live milestones."
}
```

---

## 🧪 Epistemological Verification Taxonomy

VERIDIAN rejects artificial binary labeling. Statements are evaluated under a 10-status evidentiary taxonomy:

| Status | Definition |
|---|---|
| `SUPPORTED` | Multi-source or authoritative primary records corroborate the proposition. |
| `LIKELY_SUPPORTED` | Majority consensus reporting corroborates the statement. |
| `MIXED` | Reputable outlets report conflicting, disputed, or irreconcilable evidence. |
| `UNSUPPORTED` | No authoritative external evidence discovered in public registries. |
| `CONTRADICTED` | Directly refuted by primary documentation, court filings, or peer-reviewed findings. |
| `OUTDATED` | Previously accurate, but superseded by subsequent corrections or events. |
| `UNVERIFIABLE` | Private, subjective, or epistemically untestable proposition. |
| `DEVELOPING` | Breaking or ongoing event with evolving facts. |
| `MISCONTEXTUALIZED` | Accurate quote or statistic presented in misleading context. |
| `OPINION` | Subjective value judgment rather than an empirical factual claim. |

---

## 🏛️ Repository Organization

```text
VERIDIAN/
├── frontend/                   # Next.js 16 (App Router) + TypeScript + Tailwind Workstation
│   ├── src/
│   │   ├── app/                # App Router (page.tsx, layout.tsx, globals.css)
│   │   ├── components/         # Modular Workstation Components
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
│   │       └── routes.py       # REST & SSE endpoints (/investigations, /events, /challenge)
│   ├── db/
│   │   ├── database.py         # SQLAlchemy engine & session factory (SQLite / Postgres)
│   │   └── models.py           # Database persistence models
│   ├── models/
│   │   ├── entities.py         # Domain models (AtomicClaim, SourceEntity, EvidenceItem, TimelineEvent)
│   │   └── schemas.py          # Surface linguistic screening schemas
│   ├── services/
│   │   ├── pipeline.py         # Master InvestigationPipeline orchestrator with async SSE telemetry
│   │   ├── investigation_repo.py # Database persistence & async event pub/sub
│   │   ├── claim_extractor.py  # Semantic atomic proposition extraction
│   │   ├── url_extractor.py    # Webpage scraper with hop-by-hop SSRF protection & PDF parser
│   │   ├── evidence_retriever.py # Multi-provider search retriever & passage extractor
│   │   ├── source_resolver.py  # Temporal chronology sorting, Source Independence, & Provenance
│   │   ├── nli_reasoner.py     # Semantic NLI stance classifier
│   │   ├── synthesizer.py      # Grounded summary with verified bracketed citations
│   │   └── analyzer.py         # Surface linguistic feature analyzer
│   └── utils/
│       └── validation.py       # Input boundaries and sanitization
├── legacy/                     # Archived prototypes (legacy/app.py)
├── tests/                      # Full test suite (36 unit & integration tests)
├── LICENSE                     # MIT Open Source License
└── requirements.txt            # Python dependencies
```

---

## 🧪 Testing & Validation

The backend includes 36 automated unit, integration, and security tests:

```bash
pytest -v tests/
```

- `tests/test_api_async_sse.py`: Validates instant dispatch, status polling, and async worker execution.
- `tests/test_claim_extractor.py`: Tests semantic subject-verb parsing, nested attributions, and clickbait noise rejection.
- `tests/test_nli_reasoner.py`: Verifies direct support, explicit refutation, numeric contradiction, and claim aggregation.
- `tests/test_source_resolver.py`: Tests date parsing, true chronological sorting for earliest origin, and Jaccard independence.
- `tests/test_security_ssrf.py`: Validates blocking of private subnets, loopback IPs, and cloud metadata services.
- `tests/test_pipeline.py`: End-to-end integration tests for text and single claim verification pipelines.

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
