"use client";

import React from "react";
import { FullVerificationReport, VerificationStatus } from "@/types/investigation";

export default function AssessmentHeader({ report }: { report: FullVerificationReport }) {
  const getStatusBadge = (status: VerificationStatus) => {
    switch (status) {
      case "SUPPORTED":
        return {
          bg: "bg-emerald-500/10 border-emerald-500/30 text-emerald-400",
          title: "Corroborated by Evidence",
          badge: "SUPPORTED",
          border: "border-emerald-500/40",
          icon: "✓"
        };
      case "LIKELY_SUPPORTED":
        return {
          bg: "bg-emerald-500/10 border-emerald-500/30 text-emerald-300",
          title: "Likely Supported by Reporting",
          badge: "LIKELY SUPPORTED",
          border: "border-emerald-500/30",
          icon: "✓"
        };
      case "MIXED":
        return {
          bg: "bg-amber-500/10 border-amber-500/30 text-amber-400",
          title: "Mixed & Disputed Evidence",
          badge: "MIXED EVIDENCE",
          border: "border-amber-500/40",
          icon: "⚠"
        };
      case "CONTRADICTED":
        return {
          bg: "bg-rose-500/10 border-rose-500/30 text-rose-400",
          title: "Directly Contradicted by Records",
          badge: "CONTRADICTED",
          border: "border-rose-500/40",
          icon: "✕"
        };
      case "UNSUPPORTED":
        return {
          bg: "bg-orange-500/10 border-orange-500/30 text-orange-400",
          title: "No Corroborating Evidence Found",
          badge: "UNSUPPORTED",
          border: "border-orange-500/30",
          icon: "○"
        };
      default:
        return {
          bg: "bg-zinc-800/80 border-zinc-700 text-zinc-300",
          title: "Unverifiable with Public Sources",
          badge: "UNVERIFIABLE",
          border: "border-zinc-700",
          icon: "—"
        };
    }
  };

  const style = getStatusBadge(report.overall_status);

  return (
    <div className={`w-full rounded-2xl border ${style.border} bg-zinc-900/90 p-6 sm:p-8 shadow-xl shadow-black/40`}>
      {/* Top Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-2">
          <span className={`px-3 py-1 rounded-full text-xs font-bold font-mono tracking-wider uppercase border ${style.bg}`}>
            {style.icon} {style.badge}
          </span>
          <span className="text-xs text-zinc-500 font-mono">ID: {report.analysis_id}</span>
        </div>
        <span className="text-xs text-zinc-400 font-mono">{report.timestamp}</span>
      </div>

      {/* Title / Main Claim */}
      <h2 className="text-xl sm:text-2xl font-bold text-zinc-100 mb-2 leading-snug">
        {report.title || "Investigation Assessment Report"}
      </h2>
      <p className="text-sm text-zinc-400 mb-6 leading-relaxed">
        {style.title} across {report.sources.length} indexed reporting channels and {report.claims.length} atomic factual propositions.
      </p>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-4 border-t border-zinc-800/80">
        <div className="bg-zinc-950/60 border border-zinc-800 rounded-xl p-3.5 text-center">
          <div className="text-xs font-mono text-zinc-500 uppercase mb-1">Evidence Strength</div>
          <div className="text-xl font-bold text-cyan-400">{report.evidence_strength}%</div>
        </div>

        <div className="bg-zinc-950/60 border border-zinc-800 rounded-xl p-3.5 text-center">
          <div className="text-xs font-mono text-zinc-500 uppercase mb-1">Independence</div>
          <div className="text-xl font-bold text-blue-400">{report.source_independence_score}%</div>
        </div>

        <div className="bg-zinc-950/60 border border-zinc-800 rounded-xl p-3.5 text-center">
          <div className="text-xs font-mono text-zinc-500 uppercase mb-1">Atomic Claims</div>
          <div className="text-xl font-bold text-zinc-200">{report.claims.length}</div>
        </div>

        <div className="bg-zinc-950/60 border border-zinc-800 rounded-xl p-3.5 text-center">
          <div className="text-xs font-mono text-zinc-500 uppercase mb-1">Sources Found</div>
          <div className="text-xl font-bold text-zinc-200">{report.sources.length}</div>
        </div>
      </div>
    </div>
  );
}
