# VERIDIAN — System Architecture & Implementation Map

## 1. Product Identity
- **Product Name**: VERIDIAN
- **Domain**: AI Information Verification & Research Intelligence
- **Tagline**: *Before you believe it, investigate it.*
- **Stage**: Research prototype with production-oriented application shell

---

## 2. Core Components & Honest Status

| Layer | Implementation | Status | Honest Description |
|---|---|---|---|
| **Frontend Workstation** | Next.js 16 + TypeScript + Tailwind CSS | 🟢 Implemented | Stacked card layout with SSE event listener. Not yet 3-pane workstation. |
| **Async Lifecycle** | FastAPI + `asyncio.create_task` | 🟢 Implemented | Single-process background tasks. Not production job queue. |
| **SSE Telemetry** | In-memory `asyncio.Queue` | 🟢 Implemented | Works for single server. Not distributed (no Redis Pub/Sub). |
| **Database** | SQLAlchemy 2.0 (SQLite / PostgreSQL) | 🟡 Partial | Stores JSON report blobs. Not normalized relational schema. |
| **Claim Decomposer** | `ClaimExtractor` | 🟡 Heuristic | Rule-based verb-marker SVO extraction. Not dependency parsing or LLM. |
| **Evidence Retriever** | `EvidenceRetriever` | 🟡 Basic | DuckDuckGo multi-query search + trafilatura scraping. Not multi-provider. |
| **Passage Ranking** | Lexical word overlap | 🔴 Primitive | No BM25, no dense embeddings, no cross-encoder reranking. |
| **Stance Classifier** | `NLIReasoner` | 🔴 Heuristic | Regex pattern matching for refutation/support keywords. Not semantic NLI. |
| **Source Intelligence** | `SourceResolver` | 🟡 Basic | Tier classification + Jaccard independence + chronological sorting. Not provenance graph. |
| **Evidence Summary** | `GroundedSynthesizer` | 🔴 Template | Deterministic concatenation. Not LLM generation. |
| **Citation Check** | Lexical overlap (≥2 tokens) | 🔴 Weak | Cannot detect semantic contradiction in cited passage. |
| **Security** | Hop-by-hop SSRF + explicit CORS | 🟢 Implemented | Blocks private subnets, loopback, cloud metadata. |

---

## 3. Verification Taxonomy
- `SUPPORTED`: Corroborated by multiple independent sources.
- `LIKELY_SUPPORTED`: Majority of discovered reporting corroborates.
- `MIXED`: Reputable sources report conflicting evidence.
- `UNSUPPORTED`: No authoritative external evidence discovered.
- `CONTRADICTED`: Directly refuted by discovered reporting.
- `OUTDATED`: Superseded by subsequent events.
- `UNVERIFIABLE`: Private or untestable claim.
- `DEVELOPING`: Active ongoing breaking story.
- `MISCONTEXTUALIZED`: Genuine fact in misleading framing.
- `OPINION`: Normative value judgment.
