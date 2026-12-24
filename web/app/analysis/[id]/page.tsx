"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Analysis, getAnalysis } from "@/lib/api";

const LABELS = { pending: "Pending", processing: "Processing", done: "Done", error: "Error" };

export default function AnalysisPage() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<Analysis | null>(null);
  const [fetchError, setFetchError] = useState<string | null>(null);

  useEffect(() => {
    // eslint-disable-next-line prefer-const
    let timer: ReturnType<typeof setInterval>;
    async function tick() {
      try {
        const a = await getAnalysis(id);
        setData(a);
        if (a.status === "done" || a.status === "error") clearInterval(timer);
      } catch (e) {
        setFetchError(e instanceof Error ? e.message : "Request failed");
        clearInterval(timer);
      }
    }
    tick();
    timer = setInterval(tick, 2000);
    return () => clearInterval(timer);
  }, [id]);

  if (fetchError) return <main className="mx-auto max-w-xl p-6 text-red-600">{fetchError}</main>;
  if (!data) return <main className="mx-auto max-w-xl p-6">Loading…</main>;

  const running = data.status === "pending" || data.status === "processing";

  return (
    <main className="mx-auto max-w-xl p-6">
      <h1 className="mb-2 text-2xl font-bold">{data.filename}</h1>
      <div className="flex items-center gap-2">
        {running && <span className="h-4 w-4 animate-spin rounded-full border-2 border-gray-400 border-t-transparent" />}
        <span className="font-medium">{LABELS[data.status]}</span>
      </div>
      {data.status === "error" && <p className="mt-3 text-red-600">{data.error_message}</p>}
      {/* DONE-BLOCK START (replaced on Day 6) */}
      {data.status === "done" && (
        <p className="mt-3">{data.verdict} ({Math.round((data.confidence ?? 0) * 100)}%)</p>
      )}
      {/* DONE-BLOCK END */}
    </main>
  );
}