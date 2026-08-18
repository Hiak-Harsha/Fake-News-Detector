"use client";

import React, { useState } from "react";
import Navbar from "@/components/Navbar";
import InvestigationInput from "@/components/InvestigationInput";
import InvestigationProgress from "@/components/InvestigationProgress";
import AssessmentHeader from "@/components/AssessmentHeader";
import ClaimMatrix from "@/components/ClaimMatrix";
import SourceIntelligence from "@/components/SourceIntelligence";
import GroundedReport from "@/components/GroundedReport";
import { FullVerificationReport } from "@/types/investigation";
import { verifyText, verifyClaim, verifyUrl } from "@/lib/api";

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<string>("investigate");
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<FullVerificationReport | null>(null);

  const handleStartInvestigation = async (
    input: string,
    mode: "CLAIM" | "ARTICLE" | "URL",
    depth: "QUICK" | "DEEP"
  ) => {
    setIsLoading(true);
    setError(null);
    setReport(null);

    try {
      let result: FullVerificationReport;
      if (mode === "URL") {
        result = await verifyUrl(input);
      } else if (mode === "CLAIM") {
        result = await verifyClaim(input);
      } else {
        result = await verifyText(input);
      }
      setReport(result);
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred during verification.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100 selection:bg-cyan-500/20 selection:text-cyan-300">
      <Navbar activeTab={activeTab} onSelectTab={setActiveTab} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12 space-y-8">
        {activeTab === "investigate" && (
          <>
            {/* Hero Section */}
            <div className="text-center max-w-3xl mx-auto space-y-3">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-mono bg-zinc-900 border border-zinc-800 text-zinc-400">
                <span className="w-2 h-2 rounded-full bg-cyan-400" />
                AI Information Verification & Intelligence
              </div>
              <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-zinc-100">
                Know what you're looking at.
              </h1>
              <p className="text-sm sm:text-base text-zinc-400 leading-relaxed">
                Trace claims, investigate publisher origins, cross-reference external evidence, and understand what public reporting actually supports.
              </p>
            </div>

            {/* Input Console */}
            <div className="max-w-4xl mx-auto">
              <InvestigationInput onSubmit={handleStartInvestigation} isLoading={isLoading} />
            </div>

            {/* Error Notification */}
            {error && (
              <div className="max-w-4xl mx-auto p-4 rounded-xl bg-rose-950/40 border border-rose-500/40 text-rose-300 text-sm flex items-start justify-between">
                <div>
                  <strong>Investigation Interrupted:</strong> {error}
                </div>
                <button onClick={() => setError(null)} className="text-xs text-rose-400 hover:underline ml-4">
                  Dismiss
                </button>
              </div>
            )}

            {/* Progress Stepper */}
            {isLoading && (
              <div className="max-w-4xl mx-auto">
                <InvestigationProgress />
              </div>
            )}

            {/* Results Grid */}
            {report && !isLoading && (
              <div className="max-w-5xl mx-auto space-y-8 animate-fadeIn">
                {/* 1. Assessment Header & Metrics */}
                <AssessmentHeader report={report} />

                {/* 2. Grounded Synthesis & Citations */}
                <GroundedReport summary={report.grounded_synthesis} limitations={report.epistemic_limitations} />

                {/* 3. Two Column: Claim Matrix & Source Intelligence */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  <ClaimMatrix claims={report.claims} />
                  <SourceIntelligence
                    sources={report.sources}
                    trail={report.source_trail}
                    independenceScore={report.source_independence_score}
                  />
                </div>
              </div>
            )}
          </>
        )}

        {/* METHODOLOGY TAB */}
        {activeTab === "methodology" && (
          <div className="max-w-4xl mx-auto bg-zinc-900/80 border border-zinc-800 rounded-2xl p-8 space-y-6">
            <h2 className="text-2xl font-bold text-zinc-100">TruthLens Verification Methodology</h2>
            
            <div className="space-y-4 text-sm text-zinc-300 leading-relaxed">
              <p>
                <strong className="text-zinc-100">1. Grounding Over Single-Shot Guessing:</strong> Traditional models assign a binary "Fake" or "Real" label based purely on keywords. TruthLens instead extracts atomic factual claims, retrieves authoritative reporting across news wires and fact-check registries, and compares the claim to documented evidence.
              </p>
              <p>
                <strong className="text-zinc-100">2. Source Independence & Syndication Detection:</strong> When multiple websites repeat the same wire story, TruthLens evaluates lexical and semantic overlap to distinguish independent journalistic corroboration from duplicate syndication.
              </p>
              <p>
                <strong className="text-zinc-100">3. Epistemic Transparency:</strong> TruthLens distinguishes between <em>Supported</em>, <em>Contradicted</em>, <em>Mixed/Disputed</em>, and <em>Unverifiable</em> assertions. If no evidence exists, it does not guess.
              </p>
            </div>
          </div>
        )}

        {/* SOURCES TAB */}
        {activeTab === "sources" && (
          <div className="max-w-4xl mx-auto bg-zinc-900/80 border border-zinc-800 rounded-2xl p-8 space-y-6">
            <h2 className="text-2xl font-bold text-zinc-100">Publisher Classification Tiers</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div className="p-4 bg-zinc-950 border border-emerald-500/20 rounded-xl space-y-1.5">
                <div className="font-bold text-emerald-400 uppercase">Primary Sources (.gov, .edu, journals)</div>
                <p className="text-zinc-400">Government releases, peer-reviewed scientific journals, official international bodies.</p>
              </div>

              <div className="p-4 bg-zinc-950 border border-blue-500/20 rounded-xl space-y-1.5">
                <div className="font-bold text-blue-400 uppercase">Mainstream Wires (Reuters, AP, BBC)</div>
                <p className="text-zinc-400">Global newsrooms with dedicated fact-checking, editorial boards, and multi-source corroboration.</p>
              </div>

              <div className="p-4 bg-zinc-950 border border-purple-500/20 rounded-xl space-y-1.5">
                <div className="font-bold text-purple-400 uppercase">Fact-Checking Registries (Snopes, PolitiFact)</div>
                <p className="text-zinc-400">Independent organizations verified by the International Fact-Checking Network (IFCN).</p>
              </div>

              <div className="p-4 bg-zinc-950 border border-amber-500/20 rounded-xl space-y-1.5">
                <div className="font-bold text-amber-400 uppercase">Regional Outlets & Content Aggregators</div>
                <p className="text-zinc-400">Local reporting and syndication feeds requiring cross-referencing against primary sources.</p>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
