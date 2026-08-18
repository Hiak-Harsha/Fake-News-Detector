<div align="center">

# 🛡️ VERIDIAN

### AI Information Verification & Research Intelligence Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%2016-000000.svg?logo=next.js&logoColor=white)](https://nextjs.org)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)

**"Before you believe it, investigate it."**

[Quickstart](#-quickstart) · [Architecture](#-architecture) · [What Works Now](#-what-works-now) · [Current Limitations](#-current-limitations) · [API](#-api-endpoints) · [Roadmap](#-roadmap) · [License](#-license)

---

</div>

## 📌 What Is VERIDIAN?

VERIDIAN is an open-source **information verification research platform** that decomposes articles and claims into testable atomic propositions, retrieves external evidence from public web sources, classifies stance alignment, and produces evidence-grounded investigation reports.

It is designed as a **research prototype** exploring how automated verification pipelines should work — not as a production fact-checking oracle. VERIDIAN does not determine absolute truth. It finds external reporting, identifies agreement and disagreement, and surfaces what the public record currently supports.

### The 5 Questions VERIDIAN Investigates

1. **WHAT was claimed?** — Isolates discrete factual propositions from compound text.
2. **WHO said it?** — Identifies reporting attributions and classifies publisher tiers.
3. **WHERE did it originate?** — Sorts discovered sources chronologically to identify the earliest publication.
4. **WHAT evidence exists?** — Retrieves web search results and (in DEEP/FORENSIC modes) scrapes full article text to find relevant passages.
5. **WHAT can we responsibly say?** — Produces a deterministic evidence summary with source references, identifying open questions when evidence is insufficient.

---

## 🏛️ Architecture

```text
                         ┌─────────────────────────────────┐
                         │    VERIDIAN Workstation UI      │
                         │    (Next.js 16 + Tailwind CSS)  │
                         └───────────────┬─────────────────┘
                                         │
                  POST /investigations   │   GET /investigations/{id}/events (SSE)
                                         ▼
                         ┌─────────────────────────────────┐
                         │   FastAPI Async Dispatcher      │
                         │   (asyncio background tasks)    │
                         └───────────────┬─────────────────┘
                                         │
                    ┌────────────────────┴────────────────────────┐
                    ▼                                              ▼
         ┌─────────────────────┐                       ┌─────────────────────┐
         │ Input Ingestion     │                       │ Linguistic Signal   │
         │ (Text / URL / PDF)  │                       │ Detection           │
         └──────────┬──────────┘                       └─────────────────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Claim Decomposition │
         │ (rule-based SVO)    │
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Evidence Retrieval  │
         │ (DuckDuckGo search) │
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Passage Extraction  │  ← DEEP/FORENSIC only: trafilatura web scraping
         │ (lexical ranking)   │
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Stance Classifier   │
         │ (rule-based NLI)    │  ← pattern matching, negation detection, numeric comparison
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Source Sorting &    │
         │ Independence Score  │  ← chronological sorting, Jaccard text clustering
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ Evidence Summary    │
         │ (deterministic)     │  ← template-based concatenation with source references
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │ SQLite / PostgreSQL │
         │ (SQLAlchemy 2.0)    │
         └─────────────────────┘
```

### Key Architectural Decisions

| Decision | Implementation | Production Alternative (Roadmap) |
|---|---|---|
| Background jobs | `asyncio.create_task` (single process) | Redis + Celery worker pool |
| Event streaming | In-memory `asyncio.Queue` per connection | Redis Pub/Sub |
| Database | SQLite default, PostgreSQL via `DATABASE_URL` | PostgreSQL + pgvector |
| Data model | Investigation record + JSON report blob | Normalized relational tables |
| Search | DuckDuckGo (single provider, multi-query) | Multi-provider adapters (news, academic, fact-check) |
| NLI | Rule-based pattern matching | Transformer cross-encoder (e.g. DeBERTa-v3-NLI) |
| Passage ranking | Word-overlap scoring | BM25 + dense embedding + cross-encoder reranker |
| Synthesis | Deterministic template concatenation | LLM retrieval-augmented generation |

---

## ✅ What Works Now

These capabilities are genuinely implemented and tested:

### Async Investigation Lifecycle
- `POST /api/v1/investigations` creates a database record, returns an investigation ID in <50ms, and runs the pipeline as a background task.
- Real-time Server-Sent Events (SSE) stream pipeline milestones to the browser via `EventSource`.
- Investigation status transitions: `QUEUED → PROCESSING → COMPLETED / FAILED`.

### Multi-Depth Investigation Modes
- **Quick**: 3 claims, 3 results per claim, snippet-only evidence, fast turnaround.
- **Deep**: 6 claims, 5 results per claim, full web page scraping with passage extraction.
- **Forensic**: 10 claims, 8 results per claim, full scraping, adversarial counter-evidence search.

### Claim Decomposition (Rule-Based)
- Splits multi-sentence text into individual sentences.
- Extracts subject, verb, and object using verb-marker matching (not dependency parsing).
- Detects attribution prefixes ("According to WHO...").
- Extracts temporal scope phrases ("in 2026").
- Filters clickbait noise ("Share this before it's deleted").

### Evidence Retrieval (Single Provider, Multi-Query)
- Generates multiple search query angles per claim (core, fact-check, subject, official statement).
- Searches via DuckDuckGo.
- In DEEP/FORENSIC modes, scrapes full web page text using `trafilatura` and segments into passage candidates.
- Ranks passages by lexical word overlap with the claim.

### Stance Classification (Rule-Based)
- Detects explicit refutation language ("denied", "no evidence that", "debunked", "rejected claims").
- Detects support language ("confirmed", "verified", "consistent with").
- Compares numerical values between claim and evidence.
- Detects qualifying hedges ("preliminary", "outdated", "partially").
- **This is NOT semantic entailment.** It cannot understand paraphrased contradictions or implicit disagreements.

### Source Intelligence
- Classifies source domains into tiers (Wire Service, Government, Institutional, Major News, etc.).
- Computes a Source Independence Score (0–100%) using Jaccard text similarity to detect syndicated duplicate copy.
- Sorts sources chronologically to identify the earliest discovered publication.
- **This is NOT a provenance graph.** It does not detect citation, quotation, or copy relationships between sources.

### Evidence Summary (Deterministic)
- Concatenates supported and contradicted findings into a structured summary.
- Attaches source references using a lexical overlap check (≥2 shared tokens).
- **This is NOT grounded generation.** There is no language model. It cannot paraphrase, synthesize, or reason across evidence.

### Database Persistence
- SQLAlchemy 2.0 with SQLite (default) or PostgreSQL (`DATABASE_URL`).
- Stores investigation records and SSE event history.
- Investigation reports stored as JSON blobs (not normalized relational tables).

### Document Ingestion
- Accepts `.txt`, `.md`, `.csv`, and `.pdf` file uploads.
- PDF text extraction via `pypdf` (text-based PDFs only, no OCR).
- Hop-by-hop SSRF redirect defense for URL fetching.

### Security
- SSRF protection validates destination IP on every redirect hop.
- Blocks private subnets, loopback, link-local, and cloud metadata endpoints.
- Explicit CORS origin configuration.

---

## ⚠️ Current Limitations

These are important constraints of the current implementation. The README and UI should not be interpreted as claiming these capabilities exist yet.

| Capability | Current Reality | What's Missing |
|---|---|---|
| **NLI / Stance** | Regex pattern matching for refutation and support keywords | No transformer model; cannot detect paraphrased contradictions or implicit disagreements |
| **Claim extraction** | Rule-based verb-marker SVO splitting | No dependency parsing or LLM structured extraction; misparses complex sentences |
| **Evidence ranking** | Lexical word overlap | No BM25, no dense embeddings, no cross-encoder reranking |
| **Evidence synthesis** | Template concatenation of findings | No language model; cannot paraphrase, reason, or generate natural prose |
| **Citation validation** | ≥2 shared tokens between claim and cited text | Can accept citations where the source actually contradicts the claim |
| **Provenance** | Chronological source list sorted by publication date | No citation/quotation/copy edge detection; no graph data structure |
| **Source graph** | Flat source cards in the UI | No React Flow node-edge visualization |
| **Confidence scores** | Hand-built formula: `supported_count × 0.3 + independence / 200` | Not calibrated; 10 weak blog sources can outscore 1 authoritative primary document |
| **Multi-provider search** | DuckDuckGo only (multiple query angles) | No news wire, academic, or fact-checking API adapters |
| **Background workers** | `asyncio.create_task` (in-process) | No job queue; crash = lost investigation; no horizontal scaling |
| **Database schema** | JSON report blob per investigation | Cannot query across investigations by claim, source, or entity |
| **Watchlist** | UI placeholder only | No backend model, scheduler, or notification system |
| **Multimodal** | Text + URL + document (PDF text only) | No OCR, image analysis, video, audio, or social screenshot processing |
| **DOCX support** | Not implemented despite earlier documentation | Only `.txt`, `.md`, `.csv`, `.pdf` |
| **3-pane workstation** | Stacked vertical card layout | Claims/Evidence/Sources panels not implemented |

---

## 🚀 Quickstart

### Prerequisites
- **Python 3.11+**
- **Node.js 18+** & **npm**

### Backend (FastAPI)

```bash
git clone https://github.com/Hiak-Harsha/Fake-News-Detector.git
cd Fake-News-Detector

python -m venv venv

# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt

# Run tests
pytest -v tests/

# Start backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

- API: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

- Workstation: [http://localhost:3000](http://localhost:3000)

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/investigations` | Dispatch an async investigation. Returns `investigation_id` immediately. |
| `POST` | `/api/v1/investigations/upload` | Upload a document (`.pdf`, `.txt`, `.md`) for investigation. |
| `GET` | `/api/v1/investigations/{id}/events` | SSE stream of pipeline progress milestones. |
| `GET` | `/api/v1/investigations/{id}` | Retrieve finalized investigation report. |
| `GET` | `/api/v1/investigations/{id}/status` | Check execution status (`QUEUED`, `PROCESSING`, `COMPLETED`, `FAILED`). |
| `GET` | `/api/v1/investigations` | List recent investigations. |
| `POST` | `/api/v1/investigations/{id}/challenge` | Run adversarial counter-evidence search against existing findings. |
| `GET` | `/api/v1/health` | Health and readiness probe. |

### Example

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/investigations" \
     -H "Content-Type: application/json" \
     -d '{
       "input_text": "Scientists confirmed a 14% efficiency increase in solar cells.",
       "input_type": "AUTO",
       "depth_mode": "DEEP"
     }'
```

```json
{
  "investigation_id": "inv_a84ef290c1",
  "status": "QUEUED",
  "message": "Investigation dispatched. Subscribe to /api/v1/investigations/inv_a84ef290c1/events for live progress."
}
```

---

## 🧪 Verification Taxonomy

VERIDIAN classifies claims under a 10-status evidentiary taxonomy rather than binary REAL/FAKE:

| Status | Definition |
|---|---|
| `SUPPORTED` | Multiple independent authoritative sources corroborate the proposition. |
| `LIKELY_SUPPORTED` | Majority of discovered reporting corroborates the statement. |
| `MIXED` | Reputable sources report conflicting or disputed evidence. |
| `UNSUPPORTED` | No authoritative external evidence discovered. |
| `CONTRADICTED` | Directly refuted by discovered reporting or primary records. |
| `OUTDATED` | Previously accurate but superseded by subsequent events or corrections. |
| `UNVERIFIABLE` | Private, subjective, or epistemically untestable. |
| `DEVELOPING` | Breaking or ongoing event with evolving facts. |
| `MISCONTEXTUALIZED` | Accurate statement presented in misleading context. |
| `OPINION` | Subjective value judgment rather than empirical factual claim. |

---

## 📂 Repository Structure

```text
VERIDIAN/
├── main.py                         # FastAPI application entry point
├── app/
│   ├── api/v1/routes.py            # REST & SSE endpoints
│   ├── db/
│   │   ├── database.py             # SQLAlchemy engine (SQLite / PostgreSQL)
│   │   └── models.py               # ORM models (InvestigationRecord, EventRecord)
│   ├── models/
│   │   ├── entities.py             # Domain models (AtomicClaim, SourceEntity, EvidenceItem)
│   │   └── schemas.py              # Linguistic signal schemas
│   ├── services/
│   │   ├── pipeline.py             # Investigation pipeline orchestrator
│   │   ├── investigation_repo.py   # DB persistence & SSE event pub/sub
│   │   ├── claim_extractor.py      # Rule-based SVO claim decomposition
│   │   ├── evidence_retriever.py   # DuckDuckGo multi-query search + web scraping
│   │   ├── nli_reasoner.py         # Rule-based stance classifier
│   │   ├── source_resolver.py      # Chronological sorting + Jaccard independence
│   │   ├── synthesizer.py          # Deterministic evidence summary
│   │   ├── analyzer.py             # Linguistic signal detector
│   │   └── url_extractor.py        # URL fetcher with SSRF protection + PDF parser
│   └── utils/validation.py         # Input validation
├── frontend/                       # Next.js 16 (App Router) + TypeScript + Tailwind
│   └── src/
│       ├── app/                    # Pages (page.tsx, layout.tsx)
│       ├── components/investigation/  # Canonical UI components
│       ├── lib/api.ts              # API client with SSE support
│       └── types/investigation.ts  # TypeScript domain types
├── tests/                          # Unit & integration tests
├── legacy/                         # Archived prototypes (Streamlit, TF-IDF model, synthetic data)
├── LICENSE                         # MIT License
└── requirements.txt                # Python dependencies
```

---

## 🗺️ Roadmap

These capabilities are **planned but not yet implemented**. They represent the path from "research prototype with heuristic engines" to "production intelligence platform."

### v3.0 — Intelligence Engine

| Capability | Description | Estimated Effort |
|---|---|---|
| **Transformer NLI** | Replace regex stance classifier with cross-encoder (e.g. DeBERTa-v3-NLI) | ~1 week |
| **Semantic retrieval** | Add BM25 + dense embedding + cross-encoder reranking pipeline | ~1 week |
| **LLM claim extraction** | Structured extraction of subject, predicate, object, entities, numbers, attribution | ~3-5 days |
| **Evidence fusion** | Calibrated confidence based on evidence quality, independence, source tier, temporal compatibility | ~3-5 days |
| **Grounded generation** | LLM retrieval-augmented synthesis with citation verification via entailment | ~1 week |

### v3.1 — Provenance & Graph

| Capability | Description | Estimated Effort |
|---|---|---|
| **Provenance graph** | Detect citation, quotation, copy, and syndication edges between sources | ~1 week |
| **Source graph UI** | React Flow interactive node-edge visualization | ~3-5 days |
| **Normalized database** | Relational tables for claims, evidence, sources, relationships, citations | ~3-5 days |

### v3.2 — Production Infrastructure

| Capability | Description | Estimated Effort |
|---|---|---|
| **Job queue** | Redis + Celery replacing asyncio.create_task | ~3-5 days |
| **Distributed SSE** | Redis Pub/Sub event broker for multi-worker deployments | ~3 days |
| **3-pane workstation** | Desktop Claims/Evidence/Sources panel layout | ~1 week |
| **Watchlist** | Backend CRUD + periodic re-verification + notifications | ~3-5 days |
| **Multimodal** | OCR, image provenance, video analysis | ~2-3 weeks |

---

## 🧪 Testing

Run the test suite after installing dependencies:

```bash
pip install -r requirements.txt
pytest -v tests/
```

The test suite covers:
- API dispatch, status polling, and SSE lifecycle
- Claim extraction, attribution detection, and clickbait filtering
- Stance classification (support, refutation, numeric contradiction)
- Source tier classification, date parsing, chronological sorting, and independence scoring
- SSRF blocking (private subnets, loopback, cloud metadata)
- End-to-end pipeline integration

> **Note:** Tests validate that the pipeline produces structured outputs with correct schemas. They do not yet validate reasoning correctness (e.g., "this specific claim should be classified as CONTRADICTED"). Outcome-expectation tests are on the roadmap.

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
