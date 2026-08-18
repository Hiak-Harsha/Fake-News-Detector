"use client";

import React, { useState, useRef } from "react";

interface InputComposerProps {
  onSubmit: (
    input: string,
    mode: "AUTO" | "ARTICLE" | "CLAIM" | "URL",
    depth: "QUICK" | "DEEP" | "FORENSIC"
  ) => void;
  isLoading: boolean;
}

const PRESETS = [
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

export default function InputComposer({ onSubmit, isLoading }: InputComposerProps) {
  const [inputText, setInputText] = useState("");
  const [depth, setDepth] = useState<"QUICK" | "DEEP" | "FORENSIC">("DEEP");
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Auto-infer input type
  const getInferredType = (text: string): "URL" | "CLAIM" | "ARTICLE" => {
    const trimmed = text.trim();
    if (trimmed.startsWith("http://") || trimmed.startsWith("https://")) return "URL";
    if (trimmed.split(/\s+/).length <= 20 && !trimmed.includes("\n")) return "CLAIM";
    return "ARTICLE";
  };

  const inferredType = inputText.trim() ? getInferredType(inputText) : "ARTICLE";

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim() || isLoading) return;
    onSubmit(inputText.trim(), "AUTO", depth);
  };

  const handleFileUpload = (file: File) => {
    if (file.type.startsWith("text/") || file.name.endsWith(".txt") || file.name.endsWith(".md")) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        if (content) setInputText(content);
      };
      reader.readAsText(file);
    } else {
      // For binary/PDF documents, insert file placeholder and metadata
      setInputText(`[Document File Upload: ${file.name} (${Math.round(file.size / 1024)} KB)]\nExtracting document claims for evidence verification...`);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="w-full bg-[var(--surface)] border border-[var(--border)] rounded-xl p-6 sm:p-8 shadow-xs transition-colors">
      {/* Header Statement */}
      <div className="mb-6 text-center sm:text-left">
        <h2 className="text-xl sm:text-2xl font-bold text-[var(--text-primary)] tracking-tight">
          What do you want to investigate?
        </h2>
        <p className="text-xs sm:text-sm text-[var(--text-secondary)] mt-1">
          Paste a claim, article, URL, or drop a document. Veridian decomposes claims, traces sources, and compares evidence.
        </p>
      </div>

      {/* Preset Chips */}
      <div className="flex flex-wrap items-center gap-2 mb-4">
        <span className="text-[11px] font-medium text-[var(--text-muted)] uppercase tracking-wider">
          Sample Topics:
        </span>
        {PRESETS.map((preset, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => setInputText(preset.text)}
            className="text-xs px-2.5 py-1 rounded bg-[var(--surface-muted)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--border)] border border-[var(--border-muted)] transition-colors"
          >
            {preset.label}
          </button>
        ))}
      </div>

      {/* Main Input Form */}
      <form onSubmit={handleSubmit} className="space-y-4">
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          className={`relative border rounded-lg transition-all ${
            isDragging
              ? "border-blue-500 bg-blue-50/10"
              : "border-[var(--border)] bg-[var(--surface-muted)] focus-within:border-[var(--accent)] focus-within:bg-[var(--surface)]"
          }`}
        >
          <textarea
            rows={5}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder="Paste text, enter a public URL, or drag & drop a file (PDF, TXT, DOCX)..."
            className="w-full p-4 bg-transparent text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none text-sm leading-relaxed resize-none"
            required
          />

          {/* Bottom helper bar inside input */}
          <div className="px-4 py-2 border-t border-[var(--border-muted)] flex flex-wrap items-center justify-between gap-2 text-xs text-[var(--text-muted)]">
            <div className="flex items-center gap-3">
              <span className="font-mono">
                Detected: <strong className="text-[var(--text-secondary)]">{inferredType}</strong>
              </span>
              <span>•</span>
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="text-[var(--accent-light)] hover:underline cursor-pointer flex items-center gap-1"
              >
                📎 Attach File
              </button>
              <input
                ref={fileInputRef}
                type="file"
                className="hidden"
                accept=".txt,.md,.pdf,.docx,.png,.jpg"
                onChange={(e) => {
                  if (e.target.files?.[0]) handleFileUpload(e.target.files[0]);
                }}
              />
            </div>
            <span>{inputText.length} characters</span>
          </div>
        </div>

        {/* Depth Selector & Submit */}
        <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
          {/* Depth Modes */}
          <div className="flex items-center gap-1.5 p-1 bg-[var(--surface-muted)] border border-[var(--border)] rounded-lg text-xs font-medium">
            <button
              type="button"
              onClick={() => setDepth("QUICK")}
              className={`px-3 py-1.5 rounded-md transition-all ${
                depth === "QUICK"
                  ? "bg-[var(--surface)] text-[var(--text-primary)] shadow-xs font-semibold"
                  : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
              }`}
              title="Fast evidence scan"
            >
              Quick Check
            </button>
            <button
              type="button"
              onClick={() => setDepth("DEEP")}
              className={`px-3 py-1.5 rounded-md transition-all ${
                depth === "DEEP"
                  ? "bg-[var(--surface)] text-[var(--text-primary)] shadow-xs font-semibold"
                  : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
              }`}
              title="Multi-source investigation with provenance and contradiction analysis"
            >
              Deep Investigation
            </button>
            <button
              type="button"
              onClick={() => setDepth("FORENSIC")}
              className={`px-3 py-1.5 rounded-md transition-all ${
                depth === "FORENSIC"
                  ? "bg-[var(--surface)] text-[var(--text-primary)] shadow-xs font-semibold"
                  : "text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
              }`}
              title="Maximum analysis: source graph, propagation, duplicate detection, and counter-evidence audit"
            >
              Forensic
            </button>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isLoading || !inputText.trim()}
            className={`px-6 py-2.5 rounded-lg text-sm font-medium transition-all flex items-center gap-2 ${
              isLoading || !inputText.trim()
                ? "bg-[var(--surface-muted)] text-[var(--text-muted)] cursor-not-allowed border border-[var(--border)]"
                : "bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900 hover:opacity-90 active:scale-[0.99] shadow-xs cursor-pointer"
            }`}
          >
            {isLoading ? (
              <>
                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                </svg>
                <span>Investigating Evidence...</span>
              </>
            ) : (
              <>
                <span>Investigate</span>
                <span className="font-mono">→</span>
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
