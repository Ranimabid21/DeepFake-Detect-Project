export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Analysis = {
  id: number;
  status: "pending" | "processing" | "done" | "error";
  filename: string;
  verdict: "real" | "fake" | null;
  confidence: number | null;
  frame_scores: number[]
  frame_times: number[];
  model_version: string | null;
  error_message: string | null;
};

export async function uploadFile(file: File): Promise<{ id: number; status: string }> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_URL}/api/analyses`, { method: "POST", body: form });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Upload failed (${res.status})`);
  }
  return res.json();
}

export async function getAnalysis(id: number | string): Promise<Analysis> {
  const res = await fetch(`${API_URL}/api/analyses/${id}`, { cache: "no-store" });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed (${res.status})`);
  }
  return res.json();
}