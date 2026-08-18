"use client";

import React, { useState, useEffect } from "react";
import Navbar from "@/components/Navbar";
import InputComposer from "@/components/investigation/InputComposer";
import ProgressTimeline from "@/components/investigation/ProgressTimeline";
import AssessmentOverview from "@/components/investigation/AssessmentOverview";
import ClaimMatrix from "@/components/investigation/ClaimMatrix";
import SourcePanel from "@/components/investigation/SourcePanel";
import GroundedSynthesis from "@/components/investigation/GroundedSynthesis";
import HistoryFeed from "@/components/investigation/HistoryFeed";
import { FullInvestigationReport, InvestigationProgressEvent } from "@/types/investigation";
import {
  createInvestigation,
  uploadDocumentFile,
  getInvestigation,
  subscribeInvestigationEvents
} from "@/lib/api";

export default function HomePage() {
  const [activeTab, setActiveTab] = useState<string>("investigate");
  const [isDarkMode, setIsDarkMode] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [report, setReport] = useState<FullInvestigationReport | null>(null);
  const [liveEvents, setLiveEvents] = useState<InvestigationProgressEvent[]>([]);
  const [currentInvId, setCurrentInvId] = useState<string | null>(null);

  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add("dark");
    } else {
      document.documentElement.classList.remove("dark");
    }
  }, [isDarkMode]);

  const handleStartInvestigation = async (
    input: string,
    mode: "AUTO" | "ARTICLE" | "CLAIM" | "URL",
    depth: "QUICK" | "DEEP" | "FORENSIC"
  ) => {
    setIsLoading(true);
    setError(null);
    setReport(null);
    setLiveEvents([]);

    try {
      // 1. Dispatch async investigation (<50ms)
      const res = await createInvestigation(input, mode, depth);
      const invId = res.investigation_id;
      setCurrentInvId(invId);

      // 2. Open live SSE event stream
      const unsubscribe = subscribeInvestigationEvents(
        invId,
        (evt) => {
          setLiveEvents((prev) => [...prev, evt]);
        },
        async () => {
          // Investigation completed: fetch finalized report
          try {
            const finalReport = await getInvestigation(invId);
            setReport(finalReport);
          } catch (fetchErr: any) {
            setError(fetchErr.message || "Failed to retrieve finalized investigation report.");
          } finally {
            setIsLoading(false);
          }
        },
        (err) => {
          console.error("SSE Stream error:", err);
        }
      );
    } catch (err: any) {
      setError(err.message || "An unexpected error occurred during dispatch.");
      setIsLoading(false);
    }
  };

  const handleUploadDocument = async (
    file: File,
    depth: "QUICK" | "DEEP" | "FORENSIC"
  ) => {
    setIsLoading(true);
    setError(null);
    setReport(null);
    setLiveEvents([]);

    try {
      const res = await uploadDocumentFile(file, depth);
      const invId = res.investigation_id;
      setCurrentInvId(invId);

      subscribeInvestigationEvents(
        invId,
        (evt) => {
          setLiveEvents((prev) => [...prev, evt]);
        },
        async () => {
          try {
            const finalReport = await getInvestigation(invId);
            setReport(finalReport);
          } catch (fetchErr: any) {
            setError(fetchErr.message || "Failed to retrieve document investigation report.");
          } finally {
            setIsLoading(false);
          }
        },
        (err) => {
          console.error("SSE Stream error:", err);
        }
      );
    } catch (err: any) {
      setError(err.message || "Document upload failed.");
      setIsLoading(false);
    }
  };

  const handleReloadReport = async () => {
    if (report?.investigation_id) {
      const updated = await getInvestigation(report.investigation_id);
      setReport(updated);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--background)] text-[var(--text-primary)] transition-colors">
      <Navbar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        isDarkMode={isDarkMode}
        onToggleDarkMode={() => setIsDarkMode(!isDarkMode)}
      />

      <main className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12 space-y-8">
        {activeTab === "investigate" && (
          <>
            {/* Hero Branding Statement */}
            <div className="text-center max-w-2xl mx-auto space-y-2 mb-8">
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono bg-[var(--surface)] border border-[var(--border)] text-[var(--text-secondary)]">
                <span className="w-1.5 h-1.5 rounded-full bg-blue-500" />
                VERIDIAN Research Workstation
              </div>
              <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-[var(--text-primary)]">
                Before you believe it, investigate it.
              </h1>
              <p className="text-xs sm:text-sm text-[var(--text-secondary)] leading-relaxed">
                Veridian breaks information into claims, traces where those claims came from, compares available evidence, and shows what can actually be supported.
              </p>
            </div>

            {/* Smart Input Composer */}
            <div className="max-w-3xl mx-auto">
              <InputComposer
                onSubmit={handleStartInvestigation}
                onUploadFile={handleUploadDocument}
                isLoading={isLoading}
              />
            </div>

            {/* Error Banner */}
            {error && (
              <div className="max-w-3xl mx-auto p-4 rounded-lg bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 text-xs flex items-start justify-between">
                <div>
                  <strong>Investigation Notice:</strong> {error}
                </div>
                <button onClick={() => setError(null)} className="text-xs underline ml-4 cursor-pointer">
                  Dismiss
                </button>
              </div>
            )}

            {/* Live Progress Stepper (Real-time SSE) */}
            {isLoading && (
              <div className="max-w-3xl mx-auto">
                <ProgressTimeline events={liveEvents} />
              </div>
            )}

            {/* Completed Investigation Workspace */}
            {report && !isLoading && (
              <div className="space-y-8 animate-fadeIn">
                {/* 1. Assessment Overview */}
                <AssessmentOverview report={report} />

                {/* 2. Evidence-Grounded Synthesis */}
                <GroundedSynthesis summary={report.grounded_synthesis} limitations={report.epistemic_limitations} />

                {/* 3. Master-Detail Claims Matrix */}
                <ClaimMatrix
                  claims={report.claims}
                  investigationId={report.investigation_id}
                  onRefresh={handleReloadReport}
                />

                {/* 4. Source Intelligence & Provenance */}
                <SourcePanel
                  sources={report.sources}
                  trail={report.source_trail}
                  timeline={report.timeline}
                  independenceScore={report.source_independence_score}
                />
              </div>
            )}
          </>
        )}

        {/* RESEARCH TAB */}
        {activeTab === "research" && (
          <div className="max-w-3xl mx-auto bg-[var(--surface)] border border-[var(--border)] rounded-xl p-8 space-y-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)]">
              Veridian Research Methodology & Epistemology
            </h2>
            <div className="space-y-4 text-xs sm:text-sm text-[var(--text-secondary)] leading-relaxed">
              <p>
                <strong className="text-[var(--text-primary)]">1. Grounding Over Binary Labels:</strong> Traditional models attempt to label text as "Fake" or "Real" based on surface vocabulary. Veridian extracts atomic factual claims, queries external authoritative registries, and evaluates evidence alignment.
              </p>
              <p>
                <strong className="text-[var(--text-primary)]">2. Source Independence vs Duplicate Syndication:</strong> Multiple websites often syndicate identical wire stories. Veridian uses lexical Jaccard clustering to distinguish genuine independent corroboration from duplicate copy.
              </p>
              <p>
                <strong className="text-[var(--text-primary)]">3. Epistemic Abstention:</strong> If authoritative evidence is unavailable, Veridian abstains from speculation and marks the claim as <em>Unverifiable</em> with open questions.
              </p>
            </div>
          </div>
        )}

        {/* HISTORY TAB */}
        {activeTab === "history" && (
          <div className="max-w-3xl mx-auto">
            <HistoryFeed
              onSelectInvestigation={(saved) => {
                setReport(saved);
                setActiveTab("investigate");
              }}
            />
          </div>
        )}

        {/* SOURCES TAB */}
        {activeTab === "sources" && (
          <div className="max-w-3xl mx-auto bg-[var(--surface)] border border-[var(--border)] rounded-xl p-8 space-y-6">
            <h2 className="text-xl font-bold text-[var(--text-primary)]">
              Publisher Credibility Tiers
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div className="p-3.5 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)] space-y-1">
                <div className="font-bold text-emerald-700 dark:text-emerald-400">Primary Documents & Government</div>
                <p className="text-[var(--text-secondary)]">Official releases (.gov), court filings, academic journals (.edu), and international agencies.</p>
              </div>

              <div className="p-3.5 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)] space-y-1">
                <div className="font-bold text-blue-700 dark:text-blue-400">Mainstream Wires (Reuters, AP, Bloomberg)</div>
                <p className="text-[var(--text-secondary)]">Global news agencies with rigorous multi-source corroboration standards.</p>
              </div>

              <div className="p-3.5 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)] space-y-1">
                <div className="font-bold text-purple-700 dark:text-purple-400">Fact-Checking Registries (Snopes, IFCN)</div>
                <p className="text-[var(--text-secondary)]">Independent fact-checking bodies certified by the International Fact-Checking Network.</p>
              </div>

              <div className="p-3.5 rounded-lg bg-[var(--surface-muted)] border border-[var(--border-muted)] space-y-1">
                <div className="font-bold text-[var(--text-primary)]">Established News Outlets</div>
                <p className="text-[var(--text-secondary)]">Major national publications with dedicated editorial boards and standards.</p>
              </div>
            </div>
          </div>
        )}

        {/* WATCHLIST TAB */}
        {activeTab === "watchlist" && (
          <div className="max-w-3xl mx-auto bg-[var(--surface)] border border-[var(--border)] rounded-xl p-8 space-y-4 text-center">
            <h2 className="text-xl font-bold text-[var(--text-primary)]">Continuous Monitoring Watchlist</h2>
            <p className="text-xs text-[var(--text-secondary)] max-w-md mx-auto">
              Save evolving claims to receive automatic alerts when new primary evidence or fact-checking updates emerge.
            </p>
            <div className="py-8 text-xs text-[var(--text-muted)] font-mono rounded-lg bg-[var(--surface-muted)] border border-dashed border-[var(--border)]">
              No active claim watches. Investigate an article and click "Track Claim" to add it here.
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
