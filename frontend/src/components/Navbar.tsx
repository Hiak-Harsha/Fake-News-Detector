"use client";

import React, { useEffect, useState } from "react";
import { checkApiHealth } from "@/lib/api";

interface NavbarProps {
  activeTab: string;
  onSelectTab: (tab: string) => void;
  isDarkMode: boolean;
  onToggleDarkMode: () => void;
}

export default function Navbar({
  activeTab,
  onSelectTab,
  isDarkMode,
  onToggleDarkMode,
}: NavbarProps) {
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null);

  useEffect(() => {
    checkApiHealth().then(setIsHealthy);
    const interval = setInterval(() => {
      checkApiHealth().then(setIsHealthy);
    }, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="sticky top-0 z-50 w-full border-b border-[var(--border)] bg-[var(--surface)]/90 backdrop-blur-md transition-colors">
      <div className="max-w-[1500px] mx-auto px-4 sm:px-6 lg:px-8 h-15 flex items-center justify-between">
        {/* Brand */}
        <div
          className="flex items-center gap-3 cursor-pointer select-none"
          onClick={() => onSelectTab("investigate")}
        >
          <div className="w-8 h-8 rounded bg-zinc-900 text-white dark:bg-zinc-100 dark:text-zinc-900 flex items-center justify-center font-bold text-sm tracking-widest font-mono">
            V
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-bold text-[var(--text-primary)] tracking-tight text-base">
                VERIDIAN
              </span>
              <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-[var(--surface-muted)] text-[var(--text-muted)] border border-[var(--border)]">
                Research
              </span>
            </div>
            <p className="text-[10px] text-[var(--text-muted)] tracking-tight hidden sm:block">
              Evidence, traced. Information, understood.
            </p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="hidden md:flex items-center gap-1">
          {[
            { id: "investigate", label: "Investigate" },
            { id: "research", label: "Research" },
            { id: "history", label: "History" },
            { id: "sources", label: "Sources" },
            { id: "watchlist", label: "Watchlist" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => onSelectTab(tab.id)}
              className={`px-3.5 py-1.5 rounded-md text-xs font-medium transition-all ${
                activeTab === tab.id
                  ? "bg-[var(--surface-muted)] text-[var(--text-primary)] font-semibold shadow-xs"
                  : "text-[var(--text-secondary)] hover:text-[var(--text-primary)] hover:bg-[var(--surface-muted)]/50"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>

        {/* Right Tools: Dark/Light Mode & Engine Health */}
        <div className="flex items-center gap-4">
          {/* Dark / Light Mode Toggle */}
          <button
            type="button"
            onClick={onToggleDarkMode}
            title={isDarkMode ? "Switch to Light Mode" : "Switch to Dark Mode"}
            className="p-1.5 rounded-md border border-[var(--border)] bg-[var(--surface-muted)] text-[var(--text-secondary)] hover:text-[var(--text-primary)] transition-colors text-xs flex items-center gap-1.5"
          >
            {isDarkMode ? "☀️ Light" : "🌙 Dark"}
          </button>

          {/* Engine Status */}
          <div className="flex items-center gap-1.5 text-[11px] font-mono text-[var(--text-muted)]">
            <span
              className={`w-2 h-2 rounded-full ${
                isHealthy === true
                  ? "bg-emerald-500"
                  : isHealthy === false
                  ? "bg-rose-500"
                  : "bg-amber-400 animate-pulse"
              }`}
            />
            <span className="hidden sm:inline">
              {isHealthy === true ? "Engine Online" : isHealthy === false ? "Engine Offline" : "Connecting"}
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
