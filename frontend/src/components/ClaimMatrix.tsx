"use client";

import React, { useState } from "react";
import { AtomicClaim, VerificationStatus } from "@/types/investigation";

export default function ClaimMatrix({ claims }: { claims: AtomicClaim[] }) {
  const [expandedClaimId, setExpandedClaimId] = useState<string | null>(claims[0]?.id || null);

  const getBadge = (status: VerificationStatus) => {
    switch (status) {
      case "SUPPORTED":
      case "LIKELY_SUPPORTED":
        return { color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/30", label: "SUPPORTED" };
      case "MIXED":
        return { color: "text-amber-400 bg-amber-500/10 border-amber-500/30", label: "DISPUTED / MIXED" };
      case "CONTRADICTED":
        return { color: "text-rose-400 bg-rose-500/10 border-rose-500/30", label: "CONTRADICTED" };
      default:
        return { color: "text-zinc-400 bg-zinc-800 border-zinc-700", label: "UNVERIFIED" };
    }
  };

  return (
    <div className="w-full bg-zinc-900/90 border border-zinc-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-base font-semibold text-zinc-100">Atomic Claims Matrix</h3>
          <p className="text-xs text-zinc-400">Independent claim-by-claim verification and evidence mapping.</p>
        </div>
        <span className="text-xs font-mono px-2.5 py-1 rounded bg-zinc-800 text-zinc-400">
          {claims.length} Claims
        </span>
      </div>

      <div className="space-y-3.5">
        {claims.map((claim, idx) => {
          const badge = getBadge(claim.status);
          const isExpanded = expandedClaimId === claim.id;

          return (
            <div
              key={claim.id}
              className={`border rounded-xl transition-all ${
                isExpanded ? "border-zinc-700 bg-zinc-950/70" : "border-zinc-800/80 bg-zinc-950/30 hover:border-zinc-700"
              }`}
            >
              {/* Claim Header Bar */}
              <div
                onClick={() => setExpandedClaimId(isExpanded ? null : claim.id)}
                className="p-4 cursor-pointer flex flex-wrap items-start justify-between gap-3 select-none"
              >
                <div className="flex items-start gap-3 max-w-2xl">
                  <span className="text-xs font-mono text-zinc-500 mt-0.5">#{idx + 1}</span>
                  <div>
                    <div className="text-sm font-medium text-zinc-200 leading-snug">
                      "{claim.claim_text}"
                    </div>
                    <div className="flex items-center gap-2 mt-1 text-xs text-zinc-500 font-mono">
                      <span>Subject: <strong className="text-zinc-400">{claim.subject}</strong></span>
                      <span>•</span>
                      <span>Time: <strong className="text-zinc-400">{claim.time_scope || "Recent"}</strong></span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className={`text-xs px-2.5 py-0.5 rounded-full font-mono font-semibold border ${badge.color}`}>
                    {badge.label}
                  </span>
                  <span className="text-xs text-zinc-500">{isExpanded ? "▲" : "▼"}</span>
                </div>
              </div>

              {/* Expandable Evidence Drawer */}
              {isExpanded && (
                <div className="px-4 pb-4 pt-1 border-t border-zinc-800/80 space-y-3">
                  <div className="text-xs text-zinc-400 bg-zinc-900/60 p-2.5 rounded-lg border border-zinc-800">
                    <strong className="text-zinc-300">Analysis Verdict:</strong> {claim.explanation}
                  </div>

                  {claim.evidence && claim.evidence.length > 0 ? (
                    <div>
                      <div className="text-xs font-mono text-zinc-500 mb-2 uppercase">Retrieved Evidence ({claim.evidence.length})</div>
                      <div className="space-y-2">
                        {claim.evidence.map((ev, evIdx) => (
                          <div
                            key={ev.id || evIdx}
                            className="bg-zinc-900/40 border border-zinc-800/80 rounded-lg p-3 text-xs"
                          >
                            <div className="flex items-center justify-between text-zinc-400 mb-1">
                              <span className="font-semibold text-zinc-300">{ev.source.name}</span>
                              <span className="font-mono text-zinc-500">{ev.source.tier}</span>
                            </div>
                            <p className="text-zinc-300 leading-relaxed italic">"{ev.snippet}"</p>
                            {ev.source.url && (
                              <a
                                href={ev.source.url}
                                target="_blank"
                                rel="noreferrer"
                                className="inline-block mt-2 text-cyan-400 hover:underline font-mono"
                              >
                                Direct Source Link ↗
                              </a>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <div className="text-xs text-zinc-500 py-2">
                      No external passages matched this specific assertion.
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
