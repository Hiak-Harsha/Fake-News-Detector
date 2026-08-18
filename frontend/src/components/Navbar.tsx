"use client";

import React, { useEffect, useState } from "react";
import { checkApiHealth } from "@/lib/api";

export default function Navbar({ activeTab, onSelectTab }: { activeTab: string; onSelectTab: (tab: string) => void }) {
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null);

  useEffect(() => {
    checkApiHealth().then(setIsHealthy);
    const interval = setInterval(() => {
      checkApiHealth().then(setIsHealthy);
    }, 15000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="sticky top-0 z-50 w-full border-b border-zinc-800 bg-zinc-950/80 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand */}
        <div className="flex items-center gap-3 cursor-pointer" onClick={() => onSelectTab("investigate")}>
          <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-cyan-500 to-blue-600 flex items-center justify-center font-bold text-white shadow-lg shadow-cyan-500/20">
            TL
          </div>
          <div>
            <span className="font-semibold text-zinc-100 tracking-tight text-lg">TruthLens</span>
            <span className="ml-2 text-xs px-2 py-0.5 rounded bg-zinc-800 text-zinc-400 font-mono">v2.0</span>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="hidden md:flex items-center gap-1">
          {[
            { id: "investigate", label: "Investigate" },
            { id: "methodology", label: "Methodology" },
            { id: "sources", label: "Source Intelligence" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => onSelectTab(tab.id)}
              className={`px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? "bg-zinc-800 text-zinc-100 shadow-sm"
                  : "text-zinc-400 hover:text-zinc-200 hover:bg-zinc-900"
              }`}
            >
              {tab.label}
            </button>
          ))}
          <a
            href="http://localhost:8000/docs"
            target="_blank"
            rel="noreferrer"
            className="px-3.5 py-1.5 rounded-md text-sm font-medium text-zinc-400 hover:text-zinc-200 hover:bg-zinc-900 transition-colors"
          >
            API Docs ↗
          </a>
        </nav>

        {/* System Health */}
        <div className="flex items-center gap-2">
          <div
            className={`w-2 h-2 rounded-full ${
              isHealthy === true
                ? "bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.6)]"
                : isHealthy === false
                ? "bg-rose-500 shadow-[0_0_8px_rgba(244,63,94,0.6)]"
                : "bg-amber-400 animate-pulse"
            }`}
          />
          <span className="text-xs font-mono text-zinc-400">
            {isHealthy === true ? "Engine Online" : isHealthy === false ? "Engine Offline" : "Connecting..."}
          </span>
        </div>
      </div>
    </header>
  );
}
