"use client";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <html>
      <body className="bg-zinc-950 text-zinc-100 flex items-center justify-center min-h-screen p-6">
        <div className="max-w-md w-full bg-zinc-900 border border-zinc-800 rounded-2xl p-6 text-center space-y-4">
          <h2 className="text-xl font-bold text-rose-400">System Interruption</h2>
          <p className="text-xs text-zinc-400 font-mono">{error.message || "An unexpected error occurred."}</p>
          <button
            onClick={() => reset()}
            className="px-4 py-2 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-sm font-medium text-zinc-200 transition-colors"
          >
            Retry
          </button>
        </div>
      </body>
    </html>
  );
}
