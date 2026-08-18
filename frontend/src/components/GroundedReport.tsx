"use client";

import React from "react";
import { GroundedSummary } from "@/types/investigation";

interface GroundedReportProps {
  summary: GroundedSummary;
  limitations: string;
}

export default function GroundedReport({ summary, limitations }: GroundedReportProps) {
  return (
    <div className="w-full bg-zinc-900/90 border border-zinc-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40 space-y-6">
      {/* Header */}
      <div className="border-b border-zinc-800 pb-4">
        <h3 className="text-base font-semibold text-zinc-100">Evidence-Grounded Intelligence Synthesis</h3>
        <p className="text-xs text-zinc-400">Traceable factual breakdown derived strictly from retrieved reporting passages.</p>
      </div>

      {/* Narrative Synthesis */}
      <div className="p-4 bg-zinc-950/60 border border-zinc-800 rounded-xl text-sm text-zinc-300 leading-relaxed">
        {summary.narrative_summary}
      </div>

      {/* Structured Categorical Breakdowns */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Supported Points */}
        <div className="p-4 bg-emerald-950/10 border border-emerald-500/20 rounded-xl space-y-2">
          <div className="text-xs font-bold text-emerald-400 uppercase font-mono flex items-center gap-1.5">
            <span>✓</span> What The Evidence Corroborates ({summary.supported_points.length})
          </div>
          {summary.supported_points.length > 0 ? (
            <ul className="space-y-1.5 text-xs text-zinc-300">
              {summary.supported_points.map((pt, idx) => (
                <li key={idx} className="leading-relaxed">
                  • {pt}
                </li>
              ))}
            </ul>
          ) : (
            <div className="text-xs text-zinc-500">No points fully corroborated.</div>
          )}
        </div>

        {/* Disputed / Contradicted Points */}
        <div className="p-4 bg-rose-950/10 border border-rose-500/20 rounded-xl space-y-2">
          <div className="text-xs font-bold text-rose-400 uppercase font-mono flex items-center gap-1.5">
            <span>✕</span> Disputed / Contradicted Elements ({summary.disputed_or_contradicted_points.length})
          </div>
          {summary.disputed_or_contradicted_points.length > 0 ? (
            <ul className="space-y-1.5 text-xs text-zinc-300">
              {summary.disputed_or_contradicted_points.map((pt, idx) => (
                <li key={idx} className="leading-relaxed">
                  • {pt}
                </li>
              ))}
            </ul>
          ) : (
            <div className="text-xs text-zinc-500">No direct contradictory evidence flagged.</div>
          )}
        </div>
      </div>

      {/* Unverified points */}
      {summary.unverified_points.length > 0 && (
        <div className="p-4 bg-zinc-950/40 border border-zinc-800 rounded-xl space-y-2">
          <div className="text-xs font-bold text-zinc-400 uppercase font-mono flex items-center gap-1.5">
            <span>○</span> Unverified Claims Lacking Direct Public Evidence ({summary.unverified_points.length})
          </div>
          <ul className="space-y-1.5 text-xs text-zinc-400">
            {summary.unverified_points.map((pt, idx) => (
              <li key={idx}>• {pt}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Citations List */}
      {summary.citations && summary.citations.length > 0 && (
        <div className="pt-2 border-t border-zinc-800 space-y-3">
          <div className="text-xs font-mono text-zinc-500 uppercase">Referenced Citations & Evidence Passages</div>
          <div className="space-y-2">
            {summary.citations.map((cite) => (
              <div
                key={cite.citation_num}
                className="p-3 bg-zinc-950/50 border border-zinc-800/80 rounded-lg text-xs space-y-1"
              >
                <div className="flex items-center justify-between text-zinc-400">
                  <span className="font-mono text-cyan-400 font-bold">[{cite.citation_num}] {cite.source_name}</span>
                  <span className="font-mono text-zinc-500">{cite.tier}</span>
                </div>
                <p className="text-zinc-400 italic text-[11px]">"{cite.snippet}"</p>
                {cite.url && (
                  <a
                    href={cite.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-block text-cyan-400 hover:underline font-mono text-[11px]"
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
      <div className="p-3.5 bg-blue-950/20 border border-blue-500/20 rounded-xl text-xs text-blue-300/80 leading-relaxed">
        <strong>Epistemic Verification Notice:</strong> {limitations}
      </div>
    </div>
  );
}
