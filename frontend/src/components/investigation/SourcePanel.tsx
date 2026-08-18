"use client";

import React from "react";
import { SourceEntity, SourceTrailNode, TimelineEvent } from "@/types/investigation";

interface SourcePanelProps {
  sources: SourceEntity[];
  trail: SourceTrailNode[];
  timeline: TimelineEvent[];
  independenceScore: number;
}

export default function SourcePanel({
  sources,
  trail,
  timeline,
  independenceScore,
}: SourcePanelProps) {
  const getTierBadge = (tier: string) => {
    switch (tier) {
      case "GOVERNMENT":
      case "PRIMARY_DOCUMENT":
      case "SCIENTIFIC_PAPER":
        return "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800";
      case "WIRE_SERVICE":
      case "INTERNATIONAL_ORGANIZATION":
        return "bg-blue-50 text-blue-700 dark:bg-blue-950/40 dark:text-blue-300 border-blue-200 dark:border-blue-800";
      case "FACT_CHECKER":
        return "bg-purple-50 text-purple-700 dark:bg-purple-950/40 dark:text-purple-300 border-purple-200 dark:border-purple-800";
      default:
        return "bg-zinc-50 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300 border-zinc-200 dark:border-zinc-700";
    }
  };

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-[var(--border-muted)]">
        <div>
          <h2 className="text-base font-bold text-[var(--text-primary)]">
            Source Intelligence & Provenance
          </h2>
          <p className="text-xs text-[var(--text-secondary)] mt-0.5">
            Publisher tier distribution, duplicate wire syndication analysis, and origin mapping.
          </p>
        </div>
        <div className="text-right">
          <div className="text-[10px] font-mono uppercase text-[var(--text-muted)]">Independence Metric</div>
          <div className="text-base font-bold text-blue-600 dark:text-blue-400">{independenceScore}%</div>
        </div>
      </div>

      {/* Independence Explanation */}
      <div className="p-3.5 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)] text-xs text-[var(--text-secondary)] leading-relaxed">
        <strong className="text-[var(--text-primary)]">Corroboration Analysis:</strong>{" "}
        {independenceScore >= 80
          ? "High corroboration diversity across distinct newsrooms and institutional records."
          : independenceScore >= 50
          ? "Moderate syndication detected. Several outlets appear to repeat identical wire or agency phrasing."
          : "Heavy circular copy detected. Multiple reports share the exact same underlying quote or wire passage."}
      </div>

      {/* Discovered Sources Grid */}
      <div>
        <div className="text-xs font-mono text-[var(--text-muted)] uppercase mb-3">
          Indexed Reporting Outlets ({sources.length})
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          {sources.map((src) => (
            <div
              key={src.id}
              className="p-3 rounded-lg bg-[var(--surface-muted)]/50 border border-[var(--border-muted)] flex items-center justify-between text-xs"
            >
              <div>
                <div className="font-semibold text-[var(--text-primary)]">{src.name}</div>
                <div className="text-[11px] font-mono text-[var(--text-muted)]">{src.domain}</div>
              </div>
              <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-medium border ${getTierBadge(src.tier)}`}>
                {src.tier.replace("_", " ")}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Information Propagation Trail */}
      {trail && trail.length > 0 && (
        <div className="pt-4 border-t border-[var(--border-muted)]">
          <div className="text-xs font-mono text-[var(--text-muted)] uppercase mb-3">
            Information Propagation Sequence
          </div>
          <div className="space-y-2.5 relative before:absolute before:left-3 before:top-2 before:bottom-2 before:w-0.5 before:bg-[var(--border)]">
            {trail.map((node, idx) => (
              <div key={node.source_id || idx} className="flex items-center gap-3 relative pl-8 text-xs">
                <div className="absolute left-2 w-2.5 h-2.5 rounded-full bg-blue-500 border-2 border-[var(--surface)] -translate-x-1" />
                <span className="font-semibold text-[var(--text-primary)]">{node.source_name}</span>
                <span className="text-[11px] font-mono text-[var(--text-muted)]">
                  ({node.tier.replace("_", " ")})
                </span>
                {node.is_earliest_origin && (
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                    Earliest Discovered Origin
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Chronological Timeline */}
      {timeline && timeline.length > 0 && (
        <div className="pt-4 border-t border-[var(--border-muted)]">
          <div className="text-xs font-mono text-[var(--text-muted)] uppercase mb-3">
            Chronological Timeline
          </div>
          <div className="space-y-2">
            {timeline.map((evt) => (
              <div key={evt.id} className="p-3 rounded-lg bg-[var(--surface-muted)]/30 border border-[var(--border-muted)] text-xs flex items-start gap-3">
                <span className="text-[11px] font-mono text-[var(--text-muted)] shrink-0 mt-0.5">
                  {evt.timestamp}
                </span>
                <div>
                  <div className="font-semibold text-[var(--text-primary)]">{evt.headline}</div>
                  <div className="text-[11px] text-[var(--text-secondary)] mt-0.5">{evt.description}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
