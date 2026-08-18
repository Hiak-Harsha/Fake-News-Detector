"use client";

import React, { useEffect, useState } from "react";

const STEPS = [
  { id: 1, label: "Input Ingested & Surface Signals Extracted", desc: "Normalized text and scanned stylistic markers." },
  { id: 2, label: "Decomposing Atomic Factual Claims", desc: "Isolating testable subjects, predicates, and time scopes." },
  { id: 3, label: "Querying Multi-Provider Evidence", desc: "Searching news wires, fact-checking registries, and primary sources." },
  { id: 4, label: "Evaluating Semantic NLI & Stance", desc: "Scoring claim-evidence agreement, contradictions, and nuances." },
  { id: 5, label: "Calculating Source Independence & Provenance", desc: "Detecting syndicated duplicate reporting vs independent corroboration." },
  { id: 6, label: "Synthesizing Grounded Narrative with Citations", desc: "Generating transparent, verifiable explanation." },
];

export default function InvestigationProgress() {
  const [activeStep, setActiveStep] = useState(1);

  useEffect(() => {
    const interval = setInterval(() => {
      setActiveStep((prev) => (prev < STEPS.length ? prev + 1 : prev));
    }, 900);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="w-full bg-zinc-900/90 border border-zinc-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40">
      <div className="flex items-center justify-between mb-6 pb-4 border-b border-zinc-800">
        <div>
          <h3 className="text-base font-semibold text-zinc-100 flex items-center gap-2">
            <span className="inline-block w-2.5 h-2.5 rounded-full bg-cyan-400 animate-ping" />
            Live Verification Pipeline in Progress
          </h3>
          <p className="text-xs text-zinc-400 mt-0.5">
            Step {activeStep} of {STEPS.length}
          </p>
        </div>
        <span className="text-xs font-mono text-cyan-400 bg-cyan-950/60 border border-cyan-800/60 px-2.5 py-1 rounded">
          {Math.round((activeStep / STEPS.length) * 100)}% Complete
        </span>
      </div>

      <div className="space-y-4">
        {STEPS.map((step) => {
          const isDone = step.id < activeStep;
          const isCurrent = step.id === activeStep;
          const isPending = step.id > activeStep;

          return (
            <div
              key={step.id}
              className={`flex items-start gap-3.5 p-3 rounded-xl transition-all ${
                isCurrent
                  ? "bg-zinc-800/80 border border-cyan-500/30"
                  : isDone
                  ? "bg-zinc-950/50 opacity-80"
                  : "opacity-40"
              }`}
            >
              <div className="mt-0.5">
                {isDone ? (
                  <div className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 flex items-center justify-center text-xs font-bold">
                    ✓
                  </div>
                ) : isCurrent ? (
                  <div className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-400 border border-cyan-500/40 flex items-center justify-center text-xs font-bold animate-pulse">
                    ●
                  </div>
                ) : (
                  <div className="w-5 h-5 rounded-full bg-zinc-800 border border-zinc-700 flex items-center justify-center text-xs text-zinc-500 font-mono">
                    {step.id}
                  </div>
                )}
              </div>

              <div>
                <div className={`text-sm font-medium ${isCurrent ? "text-cyan-300" : isDone ? "text-zinc-200" : "text-zinc-500"}`}>
                  {step.label}
                </div>
                <div className="text-xs text-zinc-400 mt-0.5">{step.desc}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
