"use client";

import React, { useState } from "react";
import { GroundedSummary } from "@/types/investigation";

interface GroundedSynthesisProps {
  summary: GroundedSummary;
  limitations: string;
}

export default function GroundedSynthesis({ summary, limitations }: GroundedSynthesisProps) {
  const [showWhyModal, setShowWhyModal] = useState<boolean>(false);

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[var(--border-muted)]">
        <div>
          <h2 className="text-base font-bold text-[var(--text-primary)]">
            Evidence-Grounded Intelligence Synthesis
          </h2>
          <p className="text-xs text-[var(--text-secondary)] mt-0.5">
            Traceable factual breakdown derived strictly from retrieved reporting passages.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setShowWhyModal(!showWhyModal)}
          className="px-3 py-1 rounded-md border border-[var(--border)] bg-[var(--surface-muted)] text-xs font-medium text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors cursor-pointer"
        >
          {showWhyModal ? "Hide Evidence Details" : "Why this conclusion?"}
        </button>
      </div>

      {/* Narrative Synthesis */}
      <div className="p-4 rounded-lg bg-[var(--surface-muted)]/60 border border-[var(--border-muted)] text-xs sm:text-sm text-[var(--text-secondary)] leading-relaxed space-y-2">
        <div className="font-semibold text-[var(--text-primary)] mb-1">Evidence-Grounded Summary</div>
        <p className="whitespace-pre-line">{summary.narrative_summary}</p>
      </div>

      {/* Structured Categorical Breakdowns */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Supported Points */}
        <div className="p-4 rounded-lg bg-[var(--status-supported-bg)] border border-[var(--status-supported-border)] space-y-2">
          <div className="text-xs font-bold text-[var(--status-supported-text)] uppercase font-mono flex items-center gap-1.5">
            <span>✓</span> Corroborated Points ({summary.supported_points.length})
          </div>
          {summary.supported_points.length > 0 ? (
            <ul className="space-y-2 text-xs text-[var(--text-primary)]">
              {summary.supported_points.map((pt, idx) => (
                <li key={idx} className="leading-relaxed">
                  • {pt}
                </li>
              ))}
            </ul>
          ) : (
            <div className="text-xs text-[var(--text-muted)]">No claims fully corroborated.</div>
          )}
        </div>

        {/* Disputed / Contradicted Points */}
        <div className="p-4 rounded-lg bg-[var(--status-contradicted-bg)] border border-[var(--status-contradicted-border)] space-y-2">
          <div className="text-xs font-bold text-[var(--status-contradicted-text)] uppercase font-mono flex items-center gap-1.5">
            <span>✕</span> Disputed / Contradicted Points ({summary.disputed_or_contradicted_points.length})
          </div>
          {summary.disputed_or_contradicted_points.length > 0 ? (
            <ul className="space-y-2 text-xs text-[var(--text-primary)]">
              {summary.disputed_or_contradicted_points.map((pt, idx) => (
                <li key={idx} className="leading-relaxed">
                  • {pt}
                </li>
              ))}
            </ul>
          ) : (
            <div className="text-xs text-[var(--text-muted)]">No direct contradiction discovered in available records.</div>
          )}
        </div>
      </div>

      {/* Open Questions */}
      {summary.open_questions && summary.open_questions.length > 0 && (
        <div className="p-4 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)] space-y-2">
          <div className="text-xs font-bold text-[var(--text-primary)] uppercase font-mono flex items-center gap-1.5">
            <span>❓</span> Open Questions & Missing Primary Records
          </div>
          <ul className="space-y-1.5 text-xs text-[var(--text-secondary)]">
            {summary.open_questions.map((q, idx) => (
              <li key={idx}>• {q}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Progressive Disclosure: Citations & Search Telemetry */}
      {showWhyModal && summary.citations && summary.citations.length > 0 && (
        <div className="pt-4 border-t border-[var(--border-muted)] space-y-3">
          <div className="text-xs font-mono text-[var(--text-muted)] uppercase">
            Retrieved Passages & Source Citations ({summary.citations.length})
          </div>
          <div className="space-y-2.5">
            {summary.citations.map((cite) => (
              <div
                key={cite.citation_num}
                className="p-3.5 rounded-lg bg-[var(--surface-muted)]/40 border border-[var(--border-muted)] text-xs space-y-1.5"
              >
                <div className="flex items-center justify-between text-[11px]">
                  <span className="font-bold text-[var(--text-primary)]">
                    [{cite.citation_num}] {cite.source_name}
                  </span>
                  <span className="font-mono text-[var(--text-muted)]">{cite.tier}</span>
                </div>
                <p className="text-[var(--text-secondary)] italic text-[11px] leading-relaxed">
                  "{cite.snippet}"
                </p>
                {cite.url && (
                  <a
                    href={cite.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-block text-xs text-blue-600 dark:text-blue-400 hover:underline font-mono"
                  >
                    Open Source Record ↗
                  </a>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Epistemic Limitation Callout */}
      <div className="p-3.5 rounded-lg bg-[var(--surface-muted)]/80 border border-[var(--border-muted)] text-xs text-[var(--text-muted)] leading-relaxed">
        <strong className="text-[var(--text-secondary)]">Epistemic Notice:</strong> {limitations}
      </div>
    </div>
  );
}
