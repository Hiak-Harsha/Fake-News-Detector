"use client";

import React, { useState } from "react";
import { AtomicClaim, VerificationStatus } from "@/types/investigation";
import { challengeInvestigation } from "@/lib/api";

interface ClaimMatrixProps {
  claims: AtomicClaim[];
  investigationId: string;
  onRefresh?: () => void;
}

export default function ClaimMatrix({ claims, investigationId, onRefresh }: ClaimMatrixProps) {
  const [selectedClaimId, setSelectedClaimId] = useState<string>(claims[0]?.id || "");
  const [isChallenging, setIsChallenging] = useState<boolean>(false);

  const selectedClaim = claims.find((c) => c.id === selectedClaimId) || claims[0];

  const getStatusBadge = (status: VerificationStatus) => {
    switch (status) {
      case "SUPPORTED":
      case "LIKELY_SUPPORTED":
        return {
          badge: "bg-[var(--status-supported-bg)] border-[var(--status-supported-border)] text-[var(--status-supported-text)]",
          label: "SUPPORTED",
          icon: "✓"
        };
      case "MIXED":
      case "MISCONTEXTUALIZED":
        return {
          badge: "bg-[var(--status-mixed-bg)] border-[var(--status-mixed-border)] text-[var(--status-mixed-text)]",
          label: "MIXED",
          icon: "⚠"
        };
      case "CONTRADICTED":
        return {
          badge: "bg-[var(--status-contradicted-bg)] border-[var(--status-contradicted-border)] text-[var(--status-contradicted-text)]",
          label: "CONTRADICTED",
          icon: "✕"
        };
      default:
        return {
          badge: "bg-[var(--status-unverified-bg)] border-[var(--status-unverified-border)] text-[var(--status-unverified-text)]",
          label: "UNVERIFIED",
          icon: "○"
        };
    }
  };

  const handleChallenge = async () => {
    setIsChallenging(true);
    try {
      await challengeInvestigation(investigationId);
      if (onRefresh) onRefresh();
    } catch (err) {
      console.error(err);
    } finally {
      setIsChallenging(false);
    }
  };

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs">
      <div className="flex flex-wrap items-center justify-between gap-3 mb-6 pb-4 border-b border-[var(--border-muted)]">
        <div>
          <h2 className="text-base font-bold text-[var(--text-primary)]">
            Atomic Claims Matrix
          </h2>
          <p className="text-xs text-[var(--text-secondary)] mt-0.5">
            Select an isolated assertion to inspect cited evidence, counter-sources, and critical conditions.
          </p>
        </div>
        <span className="text-xs font-mono px-2 py-1 rounded bg-[var(--surface-muted)] text-[var(--text-secondary)] border border-[var(--border)]">
          {claims.length} Claims
        </span>
      </div>

      {/* Master - Detail Split Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Claim List (5 cols) */}
        <div className="lg:col-span-5 space-y-2.5">
          {claims.map((claim, idx) => {
            const badge = getStatusBadge(claim.status);
            const isSelected = claim.id === selectedClaim?.id;

            return (
              <div
                key={claim.id}
                onClick={() => setSelectedClaimId(claim.id)}
                className={`p-3.5 rounded-lg border cursor-pointer transition-all select-none ${
                  isSelected
                    ? "border-[var(--accent-light)] bg-[var(--accent-muted)]/40 shadow-xs"
                    : "border-[var(--border)] bg-[var(--surface)] hover:bg-[var(--surface-muted)]"
                }`}
              >
                <div className="flex items-start justify-between gap-2 mb-1.5">
                  <span className="text-[11px] font-mono text-[var(--text-muted)]">
                    #{idx + 1}
                  </span>
                  <span className={`text-[10px] font-mono px-2 py-0.5 rounded font-semibold border ${badge.badge}`}>
                    {badge.icon} {badge.label}
                  </span>
                </div>

                <div className="text-xs font-medium text-[var(--text-primary)] leading-snug line-clamp-2">
                  "{claim.claim_text}"
                </div>

                <div className="flex items-center gap-2 mt-2 text-[10px] text-[var(--text-muted)] font-mono">
                  <span>Subject: {claim.subject}</span>
                  <span>•</span>
                  <span>{claim.evidence?.length || 0} Passages</span>
                </div>
              </div>
            );
          })}
        </div>

        {/* Right: Selected Claim Detail Drawer (7 cols) */}
        {selectedClaim && (
          <div className="lg:col-span-7 p-5 rounded-xl bg-[var(--surface-muted)]/40 border border-[var(--border)] space-y-5">
            {/* Header */}
            <div>
              <div className="flex items-center justify-between gap-2 mb-2">
                <span className="text-xs font-mono text-[var(--text-muted)] uppercase tracking-wider">
                  Claim Investigation Detail
                </span>
                <span className={`text-xs font-mono px-2.5 py-0.5 rounded font-semibold border ${getStatusBadge(selectedClaim.status).badge}`}>
                  {getStatusBadge(selectedClaim.status).label}
                </span>
              </div>
              <h3 className="text-sm sm:text-base font-semibold text-[var(--text-primary)] leading-snug">
                "{selectedClaim.claim_text}"
              </h3>
            </div>

            {/* Structured Parsing Breakdown */}
            <div className="grid grid-cols-3 gap-2 p-2.5 rounded-lg bg-[var(--surface)] border border-[var(--border-muted)] text-xs">
              <div>
                <div className="text-[10px] font-mono text-[var(--text-muted)]">Subject</div>
                <div className="font-medium text-[var(--text-primary)] truncate">{selectedClaim.subject}</div>
              </div>
              <div>
                <div className="text-[10px] font-mono text-[var(--text-muted)]">Predicate</div>
                <div className="font-medium text-[var(--text-primary)] truncate">{selectedClaim.predicate}</div>
              </div>
              <div>
                <div className="text-[10px] font-mono text-[var(--text-muted)]">Time Scope</div>
                <div className="font-medium text-[var(--text-primary)] truncate">{selectedClaim.time_scope || "Recent"}</div>
              </div>
            </div>

            {/* Verdict Explanation */}
            <div className="p-3.5 rounded-lg bg-[var(--surface)] border border-[var(--border-muted)] text-xs text-[var(--text-secondary)] leading-relaxed">
              <strong className="text-[var(--text-primary)]">Assessment Rationale:</strong> {selectedClaim.explanation}
            </div>

            {/* Retrieved Evidence Passages */}
            <div>
              <div className="text-xs font-mono text-[var(--text-muted)] uppercase mb-2">
                External Evidence Passages ({selectedClaim.evidence?.length || 0})
              </div>
              {selectedClaim.evidence && selectedClaim.evidence.length > 0 ? (
                <div className="space-y-2.5">
                  {selectedClaim.evidence.map((ev) => (
                    <div
                      key={ev.id}
                      className="p-3 rounded-lg bg-[var(--surface)] border border-[var(--border-muted)] text-xs space-y-1.5"
                    >
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="font-semibold text-[var(--text-primary)]">{ev.source.name}</span>
                        <span className="font-mono text-[var(--text-muted)] px-1.5 py-0.5 rounded bg-[var(--surface-muted)]">
                          {ev.source.tier.replace("_", " ")}
                        </span>
                      </div>
                      <p className="text-[var(--text-secondary)] italic leading-relaxed">
                        "{ev.snippet}"
                      </p>
                      {ev.source.url && (
                        <a
                          href={ev.source.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-block text-xs text-blue-600 dark:text-blue-400 hover:underline font-mono"
                        >
                          Source Link ↗
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-xs text-[var(--text-muted)] py-3 text-center rounded-lg bg-[var(--surface)] border border-dashed border-[var(--border)]">
                  No public evidence passages indexed for this claim.
                </div>
              )}
            </div>

            {/* What Could Change This Conclusion? */}
            {selectedClaim.what_could_change_this && selectedClaim.what_could_change_this.length > 0 && (
              <div className="p-3.5 rounded-lg bg-[var(--surface)] border border-[var(--border-muted)] space-y-2 text-xs">
                <div className="font-semibold text-[var(--text-primary)] flex items-center gap-1.5">
                  <span>💡</span> What would change this conclusion?
                </div>
                <ul className="space-y-1 text-[var(--text-secondary)]">
                  {selectedClaim.what_could_change_this.map((item, idx) => (
                    <li key={idx} className="leading-relaxed">
                      • {item}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Challenge This Conclusion Button */}
            <div className="pt-2 border-t border-[var(--border-muted)] flex items-center justify-between">
              <span className="text-[11px] text-[var(--text-muted)]">
                Suspect confirmation bias? Run an adversarial counter-search.
              </span>
              <button
                type="button"
                disabled={isChallenging}
                onClick={handleChallenge}
                className="px-3 py-1.5 rounded-md border border-[var(--border)] bg-[var(--surface)] hover:bg-[var(--surface-muted)] text-xs font-medium text-[var(--text-primary)] transition-colors cursor-pointer disabled:opacity-50"
              >
                {isChallenging ? "Searching Counter-Evidence..." : "Find Counter-Evidence"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
