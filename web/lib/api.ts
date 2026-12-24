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
};

const TOKEN_KEY = "token";
export const getToken = () => (typeof window === "undefined" ? null : localStorage.getItem(TOKEN_KEY));
export const setToken = (t: string) => localStorage.setItem(TOKEN_KEY, t);
export const clearToken = () => localStorage.removeItem(TOKEN_KEY);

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
    throw new Error(typeof body.detail === "string" ? body.detail : `Request failed (${res.status})`);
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
};

export const listAnalyses = (limit = 50, offset = 0): Promise<AnalysisSummary[]> =>
  request(`/api/analyses?limit=${limit}&offset=${offset}`);