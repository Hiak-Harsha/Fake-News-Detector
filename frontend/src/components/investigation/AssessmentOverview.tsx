"use client";

import React from "react";
import { FullInvestigationReport, VerificationStatus } from "@/types/investigation";

export default function AssessmentOverview({ report }: { report: FullInvestigationReport }) {
  const getBadgeStyle = (status: VerificationStatus) => {
    switch (status) {
      case "SUPPORTED":
      case "LIKELY_SUPPORTED":
        return {
          badge: "bg-[var(--status-supported-bg)] border-[var(--status-supported-border)] text-[var(--status-supported-text)]",
          label: "CORROBORATED BY EVIDENCE",
          icon: "✓"
        };
      case "MIXED":
      case "MISCONTEXTUALIZED":
        return {
          badge: "bg-[var(--status-mixed-bg)] border-[var(--status-mixed-border)] text-[var(--status-mixed-text)]",
          label: "DISPUTED / MIXED EVIDENCE",
          icon: "⚠"
        };
      case "CONTRADICTED":
        return {
          badge: "bg-[var(--status-contradicted-bg)] border-[var(--status-contradicted-border)] text-[var(--status-contradicted-text)]",
          label: "CONTRADICTED BY RECORDS",
          icon: "✕"
        };
      default:
        return {
          badge: "bg-[var(--status-unverified-bg)] border-[var(--status-unverified-border)] text-[var(--status-unverified-text)]",
          label: "UNVERIFIED / INSUFFICIENT DATA",
          icon: "○"
        };
    }
  };

  const style = getBadgeStyle(report.overall_status);
  const totalClaims = Math.max(report.claims_count, 1);
  const coveragePercent = Math.round(((report.supported_claims_count + report.contradicted_claims_count) / totalClaims) * 100);

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs">
      {/* Top Meta */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
        <div className="flex items-center gap-2">
          <span className={`px-2.5 py-1 rounded-md text-xs font-mono font-semibold border ${style.badge}`}>
            {style.icon} {style.label}
          </span>
          <span className="text-xs font-mono text-[var(--text-muted)]">
            {report.investigation_id}
          </span>
        </div>
        <span className="text-xs font-mono text-[var(--text-muted)]">
          {report.created_at}
        </span>
      </div>

      {/* Main Headline */}
      <h1 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)] leading-tight mb-2">
        {report.title || "Investigation Assessment Report"}
      </h1>
      <p className="text-xs sm:text-sm text-[var(--text-secondary)] leading-relaxed mb-6">
        {report.evidence_assessment} across {report.sources.length} indexed reporting channels.
      </p>

      {/* Evidence Coverage Progress Bar */}
      <div className="mb-6 p-4 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)]">
        <div className="flex items-center justify-between text-xs mb-1.5">
          <span className="font-medium text-[var(--text-primary)]">Evidence Coverage</span>
          <span className="font-mono text-[var(--text-secondary)]">{coveragePercent}%</span>
        </div>
        <div className="w-full h-2 rounded-full bg-[var(--border)] overflow-hidden">
          <div
            className="h-full bg-blue-600 dark:bg-blue-500 rounded-full transition-all duration-500"
            style={{ width: `${coveragePercent}%` }}
          />
        </div>
        <div className="text-[11px] text-[var(--text-muted)] mt-1.5">
          {report.supported_claims_count + report.contradicted_claims_count} of {report.claims_count} claims have meaningful external evidence.
        </div>
      </div>

      {/* Explainable Quantities Grid */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 pt-4 border-t border-[var(--border-muted)] text-center">
        <div className="p-2.5 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)]">
          <div className="text-[10px] uppercase font-mono text-[var(--text-muted)]">Claims Analyzed</div>
          <div className="text-lg font-bold text-[var(--text-primary)] mt-0.5">{report.claims_count}</div>
        </div>

        <div className="p-2.5 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)]">
          <div className="text-[10px] uppercase font-mono text-[var(--text-muted)]">Corroborated</div>
          <div className="text-lg font-bold text-emerald-600 dark:text-emerald-400 mt-0.5">{report.supported_claims_count}</div>
        </div>

        <div className="p-2.5 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)]">
          <div className="text-[10px] uppercase font-mono text-[var(--text-muted)]">Contradicted</div>
          <div className="text-lg font-bold text-rose-600 dark:text-rose-400 mt-0.5">{report.contradicted_claims_count}</div>
        </div>

        <div className="p-2.5 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)]">
          <div className="text-[10px] uppercase font-mono text-[var(--text-muted)]">Unresolved</div>
          <div className="text-lg font-bold text-[var(--text-secondary)] mt-0.5">{report.unresolved_claims_count}</div>
        </div>

        <div className="p-2.5 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)]">
          <div className="text-[10px] uppercase font-mono text-[var(--text-muted)]">Sources Found</div>
          <div className="text-lg font-bold text-[var(--text-primary)] mt-0.5">{report.sources.length}</div>
        </div>

        <div className="p-2.5 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)]">
          <div className="text-[10px] uppercase font-mono text-[var(--text-muted)]">Independence</div>
          <div className="text-lg font-bold text-blue-600 dark:text-blue-400 mt-0.5">{report.source_independence_score}%</div>
        </div>
      </div>
    </div>
  );
}
