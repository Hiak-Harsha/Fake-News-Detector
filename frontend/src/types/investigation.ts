/**
 * TruthLens Domain Types & Investigation Models
 */

export type VerificationStatus =
  | "SUPPORTED"
  | "LIKELY_SUPPORTED"
  | "MIXED"
  | "UNSUPPORTED"
  | "CONTRADICTED"
  | "OUTDATED"
  | "UNVERIFIABLE"
  | "DEVELOPING";

export type SourceTier =
  | "PRIMARY"
  | "MAINSTREAM_WIRE"
  | "FACT_CHECKER"
  | "REGIONAL_NEWS"
  | "AGGREGATOR"
  | "UNVERIFIED_BLOG";

export interface SourceEntity {
  id: string;
  name: string;
  domain: string;
  url?: string | null;
  author?: string | null;
  published_at?: string | null;
  tier: SourceTier;
  is_primary_source: boolean;
  is_original_origin: boolean;
  reputation_score: number;
}

export interface EvidenceItem {
  id: string;
  source: SourceEntity;
  snippet: string;
  relevance_score: number;
  relationship: "SUPPORTS" | "CONTRADICTS" | "NEUTRAL";
  published_date?: string | null;
  claim_id?: string | null;
}

export interface AtomicClaim {
  id: string;
  claim_text: string;
  subject: string;
  predicate: string;
  object_or_value?: string | null;
  time_scope?: string | null;
  status: VerificationStatus;
  confidence_score: number;
  evidence: EvidenceItem[];
  explanation: string;
}

export interface CitationItem {
  citation_num: number;
  source_name: string;
  domain: string;
  url?: string;
  tier: string;
  snippet: string;
}

export interface GroundedSummary {
  supported_points: string[];
  disputed_or_contradicted_points: string[];
  unverified_points: string[];
  timeline_evolution: string[];
  narrative_summary: string;
  citations: CitationItem[];
}

export interface SourceTrailNode {
  source_id: string;
  source_name: string;
  published_time?: string | null;
  tier: SourceTier;
  is_root: boolean;
  cites: string[];
}

export interface FullVerificationReport {
  analysis_id: string;
  input_type: "ARTICLE" | "CLAIM" | "URL" | "SCREENSHOT";
  raw_input: string;
  title?: string | null;
  overall_status: VerificationStatus;
  evidence_strength: number;
  source_independence_score: number;
  claims: AtomicClaim[];
  sources: SourceEntity[];
  source_trail: SourceTrailNode[];
  grounded_synthesis: GroundedSummary;
  linguistic_signals: Array<{
    name: string;
    severity: string;
    description: string;
    detail: string;
  }>;
  timestamp: string;
  epistemic_limitations: string;
}
