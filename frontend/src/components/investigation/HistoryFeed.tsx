"use client";

import React, { useEffect, useState } from "react";
import { FullInvestigationReport, VerificationStatus } from "@/types/investigation";
import { listInvestigations } from "@/lib/api";

interface HistoryFeedProps {
  onSelectInvestigation: (report: FullInvestigationReport) => void;
}

export default function HistoryFeed({ onSelectInvestigation }: HistoryFeedProps) {
  const [history, setHistory] = useState<FullInvestigationReport[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    listInvestigations(30).then((data) => {
      setHistory(data);
      setLoading(false);
    });
  }, []);

  const getStatusBadge = (status: VerificationStatus) => {
    switch (status) {
      case "SUPPORTED":
      case "LIKELY_SUPPORTED":
        return "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800";
      case "MIXED":
      case "MISCONTEXTUALIZED":
        return "bg-amber-50 text-amber-700 dark:bg-amber-950/40 dark:text-amber-300 border-amber-200 dark:border-amber-800";
      case "CONTRADICTED":
        return "bg-rose-50 text-rose-700 dark:bg-rose-950/40 dark:text-rose-300 border-rose-200 dark:border-rose-800";
      default:
        return "bg-zinc-50 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300 border-zinc-200 dark:border-zinc-700";
    }
  };

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs space-y-4">
      <div>
        <h2 className="text-base font-bold text-[var(--text-primary)]">
          Investigation Archive & Session History
        </h2>
        <p className="text-xs text-[var(--text-secondary)] mt-0.5">
          Access and reload past multi-source investigations.
        </p>
      </div>

      {loading ? (
        <div className="py-8 text-center text-xs text-[var(--text-muted)] font-mono">
          Loading archived investigations...
        </div>
      ) : history.length === 0 ? (
        <div className="py-8 text-center text-xs text-[var(--text-muted)] rounded-lg bg-[var(--surface-muted)] border border-dashed border-[var(--border)]">
          No investigations recorded yet in this session. Run an investigation from the Investigate tab.
        </div>
      ) : (
        <div className="space-y-2.5">
          {history.map((inv) => (
            <div
              key={inv.investigation_id}
              onClick={() => onSelectInvestigation(inv)}
              className="p-3.5 rounded-lg bg-[var(--surface-muted)]/40 hover:bg-[var(--surface-muted)] border border-[var(--border-muted)] cursor-pointer transition-all flex flex-wrap items-center justify-between gap-3"
            >
              <div className="max-w-xl">
                <div className="text-xs font-semibold text-[var(--text-primary)] leading-snug">
                  {inv.title || inv.raw_input.slice(0, 80)}
                </div>
                <div className="flex items-center gap-2 mt-1 text-[11px] font-mono text-[var(--text-muted)]">
                  <span>{inv.investigation_id}</span>
                  <span>•</span>
                  <span>{inv.created_at}</span>
                  <span>•</span>
                  <span>{inv.claims_count} Claims</span>
                </div>
              </div>

              <div className="flex items-center gap-2">
                <span className={`text-[10px] font-mono px-2.5 py-0.5 rounded font-semibold border ${getStatusBadge(inv.overall_status)}`}>
                  {inv.overall_status}
                </span>
                <span className="text-xs text-[var(--text-muted)] font-mono">→</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
