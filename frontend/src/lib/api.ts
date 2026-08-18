/**
 * VERIDIAN API Client & Real-Time SSE Streamer
 */

import { FullInvestigationReport, InvestigationProgressEvent } from "@/types/investigation";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function createInvestigation(
  inputText: string,
  inputType: "AUTO" | "ARTICLE" | "CLAIM" | "URL" = "AUTO",
  depthMode: "QUICK" | "DEEP" | "FORENSIC" = "DEEP",
  title?: string
): Promise<FullInvestigationReport> {
  const response = await fetch(`${API_BASE_URL}/api/v1/investigations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      input_text: inputText,
      input_type: inputType,
      depth_mode: depthMode,
      title: title || undefined,
    }),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({ detail: "Investigation request failed." }));
    throw new Error(err.detail || `Server error: ${response.status}`);
  }

  return response.json();
}

export async function getInvestigation(investigationId: string): Promise<FullInvestigationReport> {
  const response = await fetch(`${API_BASE_URL}/api/v1/investigations/${investigationId}`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new Error("Investigation record not found.");
  }

  return response.json();
}

export async function listInvestigations(limit: number = 20): Promise<FullInvestigationReport[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/investigations?limit=${limit}`, {
      cache: "no-store",
    });
    if (!response.ok) return [];
    return response.json();
  } catch {
    return [];
  }
}

export async function challengeInvestigation(investigationId: string): Promise<FullInvestigationReport> {
  const response = await fetch(`${API_BASE_URL}/api/v1/investigations/${investigationId}/challenge`, {
    method: "POST",
  });

  if (!response.ok) {
    throw new Error("Counter-evidence challenge failed.");
  }

  return response.json();
}

export function subscribeInvestigationEvents(
  investigationId: string,
  onEvent: (event: InvestigationProgressEvent) => void,
  onError?: (err: any) => void
): () => void {
  const eventSource = new EventSource(`${API_BASE_URL}/api/v1/investigations/${investigationId}/events`);

  eventSource.onmessage = (e) => {
    try {
      const parsed: InvestigationProgressEvent = JSON.parse(e.data);
      onEvent(parsed);
      if (parsed.event === "INVESTIGATION_COMPLETED") {
        eventSource.close();
      }
    } catch (err) {
      if (onError) onError(err);
    }
  };

  eventSource.onerror = (err) => {
    if (onError) onError(err);
    eventSource.close();
  };

  return () => eventSource.close();
}

export async function checkApiHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/health`, { cache: "no-store" });
    return response.ok;
  } catch {
    return false;
  }
}
