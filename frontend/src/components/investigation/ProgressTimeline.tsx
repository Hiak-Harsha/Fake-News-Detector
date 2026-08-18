"use client";

import React from "react";
import { InvestigationProgressEvent } from "@/types/investigation";

interface ProgressTimelineProps {
  events: InvestigationProgressEvent[];
  activeMilestone?: string;
}

const MILESTONES = [
  { key: "INGESTION", label: "Input Ingestion & Entity Resolution", desc: "Normalized input and extracted contextual metadata." },
  { key: "CLAIM_EXTRACTION", label: "Atomic Proposition Decomposition", desc: "Isolated discrete, testable factual claims." },
  { key: "EVIDENCE_RETRIEVAL", label: "Multi-Provider Evidence Retrieval", desc: "Queried news wires, scientific repositories, and fact registries." },
  { key: "NLI", label: "Semantic NLI & Stance Reasoner", desc: "Classified claim-evidence agreement, nuances, and contradictions." },
  { key: "PROVENANCE", label: "Source Independence & Provenance Trail", desc: "Detected duplicate syndicated wire phrasing vs independent corroboration." },
  { key: "SYNTHESIS", label: "Grounded Synthesis & Citation Mapping", desc: "Synthesized evidence-grounded report with transparent citations." },
];

export default function ProgressTimeline({ events, activeMilestone }: ProgressTimelineProps) {
  const getEventStatus = (key: string) => {
    const hasCompleted = events.some((e) => e.event === `${key}_COMPLETED` || e.event === "INVESTIGATION_COMPLETED");
    const isStarted = events.some((e) => e.event === `${key}_STARTED`);
    if (hasCompleted) return "DONE";
    if (isStarted) return "RUNNING";
    return "PENDING";
  };

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs">
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-[var(--border-muted)]">
        <div>
          <h3 className="text-sm font-semibold text-[var(--text-primary)] flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse" />
            Live Investigation Telemetry
          </h3>
          <p className="text-xs text-[var(--text-secondary)] mt-0.5">
            Streaming real-time execution milestones from VERIDIAN pipeline.
          </p>
        </div>
        <span className="text-xs font-mono px-2 py-0.5 rounded bg-[var(--surface-muted)] text-[var(--text-secondary)] border border-[var(--border)]">
          SSE Active
        </span>
      </div>

      <div className="space-y-3">
        {MILESTONES.map((m, idx) => {
          const status = getEventStatus(m.key);

          return (
            <div
              key={m.key}
              className={`flex items-start gap-3.5 p-3 rounded-lg border transition-all ${
                status === "RUNNING"
                  ? "bg-[var(--accent-muted)] border-[var(--accent-light)]"
                  : status === "DONE"
                  ? "bg-[var(--surface)] border-[var(--border-muted)]"
                  : "opacity-40 border-transparent"
              }`}
            >
              <div className="mt-0.5">
                {status === "DONE" ? (
                  <div className="w-5 h-5 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center justify-center text-xs font-bold">
                    ✓
                  </div>
                ) : status === "RUNNING" ? (
                  <div className="w-5 h-5 rounded-full bg-blue-500/10 text-blue-600 dark:text-blue-400 border border-blue-500/30 flex items-center justify-center text-xs font-bold animate-spin">
                    ◌
                  </div>
                ) : (
                  <div className="w-5 h-5 rounded-full bg-[var(--surface-muted)] text-[var(--text-muted)] border border-[var(--border)] flex items-center justify-center text-xs font-mono">
                    {idx + 1}
                  </div>
                )}
              </div>

              <div className="flex-1">
                <div className="text-xs font-medium text-[var(--text-primary)]">
                  {m.label}
                </div>
                <div className="text-[11px] text-[var(--text-secondary)] mt-0.5">
                  {m.desc}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
