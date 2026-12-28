"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { Analysis, getAnalysis } from "@/lib/api";
import VerdictCard from "@/components/VerdictCard";
import FrameChart from "@/components/FrameChart";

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

      {data.status === "done" && (
        <div className="mt-4 space-y-6">
          <VerdictCard a={data} />
          {data.frame_scores.length === 1 && (
            <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-900">
              Image analysis is less reliable than video analysis (about 62% accuracy in our tests). For the best result, upload a short video.
            </p>
          )}
          {data.frame_scores.length > 1 && (
            <section>
              <h2 className="mb-2 font-semibold">Fake score per frame</h2>
              <FrameChart scores={data.frame_scores} times={data.frame_times} />
              <p className="text-sm text-gray-600">
                Frames above the dashed line (0.5) are the most suspect. The first 1 to 2 seconds
                always start low while the model warms up, so don&apos;t read too much into them.
              </p>
            </section>
          )}
          <p className="text-xs text-gray-500">
            The model was trained on Celeb-DF. It can miss other kinds of manipulation
            (AUC 0.70 on FaceForensics++). Images are less reliable than videos (about 62% accuracy).
          </p>
        </div>
      )}

      <Link href="/" className="mt-6 inline-block rounded-lg bg-gray-900 px-4 py-2 text-white">
        Analyze another file
      </Link>
    </main>
  );
}