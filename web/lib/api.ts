export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Analysis = {
  id: number;
  status: "pending" | "processing" | "done" | "error";
  filename: string;
  verdict: "real" | "fake" | null;
  confidence: number | null;
  frame_scores: number[];
  frame_times: number[];
  model_version: string | null;
  error_message: string | null;
  processing_seconds: number | null;
};

const TOKEN_KEY = "token";
export const getToken = () => (typeof window === "undefined" ? null : localStorage.getItem(TOKEN_KEY));
export const setToken = (t: string) => localStorage.setItem(TOKEN_KEY, t);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);
function messageFor(status: number, detail: unknown): string {
  // The API's own text is the most precise, e.g. "File too large. Maximum size is 100 MB"
  if (typeof detail === "string" && status < 500 && status !== 422) return detail;
  switch (status) {
    case 400: return "This file can't be accepted. Check its format and size.";
    case 401: return "Your session has expired. Please log in again.";
    case 413: return "This file is too large. The maximum size is 100 MB.";
    case 422: return "Some information is missing or invalid. Check it and try again.";
    default:
      return status >= 500
        ? "Something went wrong on our side. Please try again in a moment."
        : `Request failed (${status})`;
  }
}
async function request(path: string, init: RequestInit = {}) {
  const headers = new Headers(init.headers);
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const res = await fetch(`${API_URL}${path}`, { ...init, headers, cache: "no-store" });
  if (res.status === 401 && !path.startsWith("/api/auth/")) {
    clearToken();
    // eslint-disable-next-line @next/next/no-location-assign-relative-destination
    window.location.href = "/login";
    throw new Error("Please log in again");
  }
    if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(messageFor(res.status, body.detail));
  }
  return res.json();
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const register = (email: string, password: string) => request("/api/auth/register", json({ email, password }));
export const login = (email: string, password: string): Promise<{ access_token: string }> =>
  request("/api/auth/login", json({ email, password }));

export function uploadFile(file: File): Promise<{ id: number; status: string }> {
  const form = new FormData();
  form.append("file", file);
  return request("/api/analyses", { method: "POST", body: form });
}

export const getAnalysis = (id: number | string): Promise<Analysis> => request(`/api/analyses/${id}`);
export type AnalysisSummary = {
  id: number;
  filename: string;
  status: "pending" | "processing" | "done" | "error";
  verdict: "real" | "fake" | null;
  confidence: number | null;
  model_version: string | null;
  created_at: string;
  processing_seconds: number | null;
};

export const listAnalyses = (limit = 50, offset = 0): Promise<AnalysisSummary[]> =>
  request(`/api/analyses?limit=${limit}&offset=${offset}`);
