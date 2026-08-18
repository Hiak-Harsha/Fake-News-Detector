"use client";

import React, { useState } from "react";

interface InvestigationInputProps {
  onSubmit: (input: string, mode: "CLAIM" | "ARTICLE" | "URL", depth: "QUICK" | "DEEP") => void;
  isLoading: boolean;
}

const PRESET_EXAMPLES = [
  {
    label: "🔬 Scientific Discovery",
    mode: "ARTICLE" as const,
    text: "Scientists at the International Renewable Energy Consortium confirmed a 14% efficiency increase in solar photovoltaic cells using perovskite tandem layers, verified across three independent university laboratories."
  },
  {
    label: "🚨 Viral Deception Claim",
    mode: "ARTICLE" as const,
    text: "SHOCKING! Secret mind-control chemical plot exposed inside city water supply by anonymous whistleblowers! Doctors and politicians are desperate to keep this video banned. Share before it gets censored!!!"
  },
  {
    label: "📈 Economic Assertion",
    mode: "CLAIM" as const,
    text: "The Ministry of Finance published the quarterly GDP report showing a 7.2% annual growth rate."
  },
  {
    label: "🌐 Web Article URL",
    mode: "URL" as const,
    text: "https://www.nature.com"
  }
];

export default function InvestigationInput({ onSubmit, isLoading }: InvestigationInputProps) {
  const [mode, setMode] = useState<"CLAIM" | "ARTICLE" | "URL">("ARTICLE");
  const [depth, setDepth] = useState<"QUICK" | "DEEP">("DEEP");
  const [inputText, setInputText] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || isLoading) return;
    onSubmit(inputText.trim(), mode, depth);
  };

  const handleSelectPreset = (preset: typeof PRESET_EXAMPLES[0]) => {
    setMode(preset.mode);
    setInputText(preset.text);
  };

  return (
    <div className="w-full bg-zinc-900/70 border border-zinc-800 rounded-2xl p-6 sm:p-8 shadow-xl shadow-black/40 backdrop-blur-sm">
      {/* Mode Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <div className="inline-flex p-1 bg-zinc-950 border border-zinc-800 rounded-xl">
          {[
            { id: "ARTICLE", label: "Full Article" },
            { id: "CLAIM", label: "Atomic Claim" },
            { id: "URL", label: "Web URL" },
          ].map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setMode(item.id as any)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                mode === item.id
                  ? "bg-zinc-800 text-zinc-100 shadow-sm"
                  : "text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>

        {/* Depth Selector */}
        <div className="flex items-center gap-3 text-xs text-zinc-400 font-mono">
          <span>Depth:</span>
          <button
            type="button"
            onClick={() => setDepth("QUICK")}
            className={`px-2.5 py-1 rounded border transition-colors ${
              depth === "QUICK"
                ? "border-cyan-500/50 bg-cyan-500/10 text-cyan-400"
                : "border-zinc-800 hover:border-zinc-700"
            }`}
          >
            Quick Scan
          </button>
          <button
            type="button"
            onClick={() => setDepth("DEEP")}
            className={`px-2.5 py-1 rounded border transition-colors ${
              depth === "DEEP"
                ? "border-blue-500/50 bg-blue-500/10 text-blue-400"
                : "border-zinc-800 hover:border-zinc-700"
            }`}
          >
            Deep Verification
          </button>
        </div>
      </div>

      {/* Preset Quick Chips */}
      <div className="flex flex-wrap items-center gap-2 mb-4">
        <span className="text-xs text-zinc-500 font-medium">Try Preset:</span>
        {PRESET_EXAMPLES.map((preset, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => handleSelectPreset(preset)}
            className="text-xs px-2.5 py-1 rounded-md bg-zinc-800/80 hover:bg-zinc-700 text-zinc-300 border border-zinc-700/50 transition-colors"
          >
            {preset.label}
          </button>
        ))}
      </div>

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="space-y-4">
        {mode === "URL" ? (
          <div>
            <input
              type="url"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder="https://example.com/news/article-headline"
              className="w-full px-4 py-3.5 bg-zinc-950 border border-zinc-800 rounded-xl text-zinc-100 placeholder:text-zinc-600 focus:outline-none focus:ring-2 focus:ring-cyan-500/30 focus:border-cyan-500/50 transition-all font-mono text-sm"
              required
            />
          </div>
        ) : (
          <div>
            <textarea
              rows={5}
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={
                mode === "CLAIM"
                  ? "Enter a specific factual assertion (e.g. 'Company X acquired Startup Y for $2B')..."
                  : "Paste the full news article body, editorial report, or press release to analyze..."
              }
              className="w-full px-4 py-3.5 bg-zinc-950 border border-zinc-800 rounded-xl text-zinc-100 placeholder:text-zinc-600 focus:outline-none focus:ring-2 focus:ring-cyan-500/30 focus:border-cyan-500/50 transition-all text-sm leading-relaxed resize-none"
              required
            />
          </div>
        )}

        <div className="flex items-center justify-between pt-2">
          <span className="text-xs text-zinc-500">
            {inputText.length > 0 ? `${inputText.length} characters` : "Minimum 10 characters"}
          </span>

          <button
            type="submit"
            disabled={isLoading || !inputText.trim()}
            className={`px-6 py-2.5 rounded-xl font-medium text-sm flex items-center gap-2 transition-all ${
              isLoading || !inputText.trim()
                ? "bg-zinc-800 text-zinc-500 cursor-not-allowed"
                : "bg-gradient-to-r from-cyan-500 to-blue-600 text-white shadow-lg shadow-cyan-500/20 hover:brightness-110 active:scale-[0.98]"
            }`}
          >
            {isLoading ? (
              <>
                <svg className="animate-spin h-4 w-4 text-white" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
                <span>Investigating Evidence...</span>
              </>
            ) : (
              <>
                <span>Launch Investigation</span>
                <span className="font-mono">→</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
