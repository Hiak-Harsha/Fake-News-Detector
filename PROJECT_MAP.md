# VERIDIAN — System Architecture & Implementation Map

## 1. Product Identity
- **Product Name**: VERIDIAN
- **Domain**: AI Information Verification & Research Intelligence
- **Tagline**: *Evidence, traced. Information, understood. (Trace the claim. Find the evidence.)*

---

## 2. Core Capabilities & Architecture

| Layer | Implementation | Description |
|---|---|---|
| **Frontend Workstation** | Next.js 16 + TypeScript + Tailwind CSS | Editorial intelligence layout, Master-Detail Claim Matrix, live SSE telemetry, source intelligence panel, light/dark modes. |
| **Ingestion Engine** | FastAPI + Trafilatura + SSRF Guard | Multi-modal text, single claim, and public URL extraction with strict private subnet protection. |
| **Claim Decomposer** | `ClaimExtractor` | Decomposes compound paragraphs into atomic testable factual propositions. |
| **Evidence Retriever** | `EvidenceRetriever` | Queries live DuckDuckGo / news wire / fact-checking indexes. Zero synthetic fallback generation. |
| **Source Intelligence** | `SourceResolver` | Classifies publisher credibility tiers, computes lexical Jaccard Source Independence, and builds propagation trails distinguishing temporal origin from tier. |
| **Semantic Reasoner** | `NLIReasoner` | Classifies stance (`SUPPORTS`, `CONTRADICTS`, `NEUTRAL`, `QUALIFIES`, `CONTEXTUALIZES`). |
| **Grounded Synthesizer**| `GroundedSynthesizer` | Generates evidence-grounded narratives, inline `[Source, Date]` citations, and critical "What could change this?" hypotheses. |
| **Event Streamer** | `InvestigationRepository` (SSE) | Server-Sent Events broadcasting real-time pipeline milestone telemetry. |

---

## 3. Verification Taxonomy
- `SUPPORTED`: Fully corroborated by primary or multi-wire records.
- `LIKELY_SUPPORTED`: Corroborated by majority consensus reporting.
- `MIXED`: Disputed or conflicting assertions across reputable outlets.
- `UNSUPPORTED`: No external evidence indexed.
- `CONTRADICTED`: Directly refuted by primary or fact-checking records.
- `OUTDATED`: Superseded by subsequent events.
- `UNVERIFIABLE`: Private or untestable claim.
- `DEVELOPING`: Active ongoing breaking story.
- `MISCONTEXTUALIZED`: Genuine fact presented in misleading framing.
- `OPINION`: Normative value judgment.
