"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AnalysisSummary, listAnalyses } from "@/lib/api";
import Link from "next/link";

const BADGE = {
  pending: "bg-gray-200 text-gray-800",
  processing: "bg-blue-100 text-blue-800",
  done: "bg-green-100 text-green-800",
  error: "bg-red-100 text-red-800",
};

export default function HistoryPage() {
  const router = useRouter();
  const [rows, setRows] = useState<AnalysisSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listAnalyses().then(setRows).catch((e) => setError(e instanceof Error ? e.message : "Request failed"));
  }, []);

  if (error) return <main className="mx-auto max-w-3xl p-6 text-red-600">{error}</main>;
    if (!rows) {
    return (
      <main className="mx-auto max-w-3xl p-6" aria-busy="true">
        <h1 className="mb-4 text-2xl font-bold">History</h1>
        <p className="sr-only">Loading…</p>
        <div className="space-y-3">
          {[1, 2, 3].map((n) => <div key={n} className="h-10 animate-pulse rounded bg-gray-200" />)}
        </div>
      </main>
    );
  }
  if (rows.length === 0) {
    return (
      <main className="mx-auto max-w-3xl p-6">
        <h1 className="mb-4 text-2xl font-bold">History</h1>
        <p className="text-gray-600">No analysis yet.</p>
        <Link href="/" className="mt-4 inline-block rounded-lg bg-gray-900 px-4 py-2 text-white">
          Upload a file
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="mb-4 text-2xl font-bold">History</h1>
      {rows.length === 0 && <p>No analyses yet.</p>}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b">
              <th className="p-2">File</th><th className="p-2">Status</th><th className="p-2">Verdict</th>
              <th className="p-2">Confidence</th><th className="p-2">Model</th><th className="p-2">Date</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id} tabIndex={0} onClick={() => router.push(`/analysis/${r.id}`)}
                onKeyDown={(e) => e.key === "Enter" && router.push(`/analysis/${r.id}`)}
                className="cursor-pointer border-b hover:bg-gray-50 hover:text-gray-900">
                <td className="p-2 break-all">{r.filename}</td>
                <td className="p-2"><span className={`rounded px-2 py-0.5 ${BADGE[r.status]}`}>{r.status}</span></td>
                <td className="p-2">{r.verdict ?? "–"}</td>
                <td className="p-2">{r.confidence !== null ? `${Math.round(r.confidence * 100)}%` : "–"}</td>
                <td className="p-2">{r.model_version ?? "–"}</td>
                <td className="p-2">{new Date(r.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}