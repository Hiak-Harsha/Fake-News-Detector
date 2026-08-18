"use client";

import React from "react";
import { SourceEntity, SourceTrailNode } from "@/types/investigation";

interface SourceIntelligenceProps {
  sources: SourceEntity[];
  trail: SourceTrailNode[];
  independenceScore: number;
}

export default function SourceIntelligence({
  sources,
  trail,
  independenceScore,
}: SourceIntelligenceProps) {
  const tierBadges: Record<string, string> = {
    PRIMARY: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
    MAINSTREAM_WIRE: "bg-blue-500/10 text-blue-400 border-blue-500/30",
    FACT_CHECKER: "bg-purple-500/10 text-purple-400 border-purple-500/30",
    REGIONAL_NEWS: "bg-cyan-500/10 text-cyan-400 border-cyan-500/30",
    AGGREGATOR: "bg-amber-500/10 text-amber-400 border-amber-500/30",
    UNVERIFIED_BLOG: "bg-rose-500/10 text-rose-400 border-rose-500/30",
  };

  return (
    <div className="w-full bg-zinc-900/90 border border-zinc-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40 space-y-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-zinc-800 pb-4">
        <div>
          <h3 className="text-base font-semibold text-zinc-100">Source Intelligence & Provenance</h3>
          <p className="text-xs text-zinc-400">Publisher classification, duplicate syndication detection, and origin mapping.</p>
        </div>
        <div className="text-right">
          <div className="text-xs font-mono text-zinc-500">Independence Metric</div>
          <div className="text-lg font-bold text-blue-400">{independenceScore}%</div>
        </div>
      </div>

      {/* Independence Callout */}
      <div className="p-4 bg-zinc-950/60 border border-zinc-800 rounded-xl flex items-start gap-3 text-xs text-zinc-300">
        <span className="text-blue-400 text-sm font-bold">ℹ</span>
        <div>
          <strong className="text-zinc-200">Source Independence Analysis:</strong>{" "}
          {independenceScore >= 80
            ? "High corroboration diversity across independent newsrooms and primary records."
            : independenceScore >= 50
            ? "Moderate syndication detected. Several outlets appear to repeat identical wire or agency phrasing."
            : "Heavy syndication / circular copy detected. Multiple reports share the exact same underlying quote or wire passage."}
        </div>
      </div>

      {/* Sources Grid */}
      <div>
        <div className="text-xs font-mono text-zinc-500 uppercase mb-3">Discovered Publishers & Outlets ({sources.length})</div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {sources.map((src) => (
            <div
              key={src.id}
              className="p-3.5 bg-zinc-950/40 border border-zinc-800/80 rounded-xl flex items-center justify-between text-xs"
            >
              <div>
                <div className="font-semibold text-zinc-200">{src.name}</div>
                <div className="text-zinc-500 font-mono text-[11px]">{src.domain}</div>
              </div>

              <span className={`px-2 py-0.5 rounded-full font-mono text-[10px] border ${tierBadges[src.tier] || "bg-zinc-800 text-zinc-400 border-zinc-700"}`}>
                {src.tier.replace("_", " ")}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Provenance Trail */}
      {trail && trail.length > 0 && (
        <div className="pt-2 border-t border-zinc-800">
          <div className="text-xs font-mono text-zinc-500 uppercase mb-3">Information Propagation Trail</div>
          <div className="space-y-2 relative before:absolute before:left-3 before:top-2 before:bottom-2 before:w-0.5 before:bg-zinc-800">
            {trail.map((node, idx) => (
              <div key={node.source_id || idx} className="flex items-center gap-3 relative pl-8 text-xs">
                <div className="absolute left-2 w-2.5 h-2.5 rounded-full bg-cyan-400 border-2 border-zinc-950 -translate-x-1" />
                <span className="font-semibold text-zinc-200">{node.source_name}</span>
                <span className="text-zinc-500 font-mono">({node.tier.replace("_", " ")})</span>
                {node.is_root && (
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                    Earliest Identified Origin
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
