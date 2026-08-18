/**
 * TruthLens API Client
 */

import { FullVerificationReport } from "@/types/investigation";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function verifyText(text: string): Promise<FullVerificationReport> {
  const response = await fetch(`${API_BASE_URL}/api/v1/verify/text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, extract_deep_evidence: true }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: "Verification request failed." }));
    throw new Error(errorData.detail || `Server error: ${response.status}`);
  }

  return response.json();
}

export async function verifyClaim(claim: string): Promise<FullVerificationReport> {
  const response = await fetch(`${API_BASE_URL}/api/v1/verify/claim`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ claim }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: "Claim verification failed." }));
    throw new Error(errorData.detail || `Server error: ${response.status}`);
  }

  return response.json();
}

export async function verifyUrl(url: string): Promise<FullVerificationReport> {
  const response = await fetch(`${API_BASE_URL}/api/v1/verify/url`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: "URL verification failed." }));
    throw new Error(errorData.detail || `Server error: ${response.status}`);
  }

  return response.json();
}

export async function checkApiHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/health`, { cache: "no-store" });
    return response.ok;
  } catch {
    return false;
  }
}
