/**
 * VERIDIAN Domain Types & Investigation Models
 */

export type VerificationStatus =
  | "SUPPORTED"
  | "LIKELY_SUPPORTED"
  | "MIXED"
  | "UNSUPPORTED"
  | "CONTRADICTED"
  | "OUTDATED"
  | "UNVERIFIABLE"
  | "DEVELOPING"
  | "MISCONTEXTUALIZED"
  | "OPINION"
  | "UNRESOLVED";

export type SourceTier =
  | "PRIMARY_DOCUMENT"
  | "GOVERNMENT"
  | "SCIENTIFIC_PAPER"
  | "INTERNATIONAL_ORGANIZATION"
  | "WIRE_SERVICE"
  | "ESTABLISHED_NEWS"
  | "LOCAL_NEWS"
  | "FACT_CHECKER"
  | "SPECIALIST_PUBLICATION"
  | "AGGREGATOR"
  | "SOCIAL_MEDIA"
  | "PERSONAL_BLOG"
  | "UNKNOWN";

export type EvidenceRelationship =
  | "SUPPORTS"
  | "CONTRADICTS"
  | "NEUTRAL"
  | "PARTIALLY_SUPPORTS"
  | "CONTEXTUALIZES"
  | "OUTDATES"
  | "QUALIFIES";

export interface SourceEntity {
  id: string;
  name: string;
  domain: string;
  url?: string | null;
  author?: string | null;
  published_at?: string | null;
  retrieved_at: string;
  tier: SourceTier;
  is_primary_source: boolean;
  is_earliest_discovered_origin: boolean;
  independence_group?: string | null;
  relationship_confidence: number;
}

export interface EvidenceItem {
  id: string;
  source: SourceEntity;
  snippet: string;
  relevance_score: number;
  relationship: EvidenceRelationship;
  published_date?: string | null;
  retrieved_at: string;
  query_used?: string | null;
  claim_id?: string | null;
}

export interface CounterEvidenceBundle {
  counter_snippets: EvidenceItem[];
  contradictions_found: number;
  alternative_interpretations: string[];
  impact_on_assessment: string;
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
  counter_evidence?: CounterEvidenceBundle | null;
  what_could_change_this: string[];
  explanation: string;
}

export interface CitationItem {
  citation_num: number;
  source_name: string;
  domain: string;
  url?: string | null;
  tier: string;
  snippet: string;
  published_date?: string | null;
}

export interface TimelineEvent {
  id: string;
  timestamp: string;
  headline: string;
  source_name: string;
  tier: SourceTier;
  description: string;
}

export interface GroundedSummary {
  supported_points: string[];
  disputed_or_contradicted_points: string[];
  unverified_points: string[];
  evidence_grounded_version: string;
  narrative_summary: string;
  citations: CitationItem[];
  open_questions: string[];
}

export interface SourceTrailNode {
  source_id: string;
  source_name: string;
  published_time?: string | null;
  tier: SourceTier;
  is_earliest_origin: boolean;
  cites: string[];
  relationship_to_parent: string;
}

export interface LinguisticSignal {
  name: string;
  severity: string;
  description: string;
  detail: string;
}

export interface FullInvestigationReport {
  investigation_id: string;
  input_type: string;
  raw_input: string;
  title?: string | null;
  overall_status: VerificationStatus;
  evidence_assessment: string;
  evidence_strength: number;
  source_independence_score: number;
  claims_count: number;
  supported_claims_count: number;
  contradicted_claims_count: number;
  unresolved_claims_count: number;
  claims: AtomicClaim[];
  sources: SourceEntity[];
  source_trail: SourceTrailNode[];
  timeline: TimelineEvent[];
  grounded_synthesis: GroundedSummary;
  linguistic_signals: LinguisticSignal[];
  created_at: string;
  models_used: Record<string, string>;
  epistemic_limitations: string;
}

export interface InvestigationProgressEvent {
  investigation_id: string;
  event: string;
  timestamp: string;
  data: Record<string, any>;
}
