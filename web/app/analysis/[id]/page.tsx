"use client";
import { Suspense, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { Analysis, getAnalysis } from "@/lib/api";
import VerdictCard from "@/components/VerdictCard";
import FrameChart from "@/components/FrameChart";

const LABELS = { pending: "Pending", processing: "Processing", done: "Done", error: "Error" };

function AnalysisView() {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<Analysis | null>(null);
  const [fetchError, setFetchError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout> | undefined;

    async function tick() {
      try {
        const result = await getAnalysis(id);
        if (!active) return;
        setData(result);
        // Check again every 2 seconds until the analysis is finished
        if (result.status === "pending" || result.status === "processing") {
          timer = setTimeout(tick, 2000);
        }
      } catch (e) {
        if (active) setFetchError(e instanceof Error ? e.message : "Request failed");
      }
    }

    tick();
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [id]);

  if (fetchError) {
    return (
      <main className="mx-auto max-w-xl p-6">
        <p role="alert" className="text-red-600">{fetchError}</p>
        <Link href="/" className="mt-4 inline-block underline">Back to upload</Link>
      </main>
    );
  }
  if (!data) return <main className="mx-auto max-w-xl p-6">Loading…</main>;

  const running = data.status === "pending" || data.status === "processing";

  return (
    <main className="mx-auto max-w-xl p-6">
      <h1 className="mb-2 break-all text-2xl font-bold">{data.filename}</h1>
      <div className="flex items-center gap-2">
        {running && <span className="h-4 w-4 animate-spin rounded-full border-2 border-gray-400 border-t-transparent" />}
        <span className="font-medium">{LABELS[data.status]}</span>
      </div>

      {data.status === "error" && (
        <div role="alert" className="mt-4 rounded border border-red-300 bg-red-50 p-4 text-red-800">
          <p className="font-medium">Analysis failed</p>
          <p className="mt-1">{data.error_message ?? "Something went wrong during the analysis."}</p>
          <Link href="/" className="mt-4 inline-block rounded bg-red-600 px-4 py-2 text-white hover:bg-red-700">
            Retry
          </Link>
        </div>
      )}

      {data.status === "done" && (
        <div className="mt-4 space-y-6">
          <VerdictCard a={data} />
          <div className="text-sm text-gray-600">
          {data.processing_seconds !== null && <p>Processed in {data.processing_seconds} seconds.</p>}
  <p>The confidence is the model&apos;s estimate, not proof.</p>
</div>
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

      {data.status !== "error" && (
        <Link href="/" className="mt-6 inline-block rounded-lg bg-gray-900 px-4 py-2 text-white">
          Analyze another file
        </Link>
      )}
    </main>
  );
}

export default function AnalysisPage() {
  return (
    <Suspense fallback={<main className="mx-auto max-w-xl p-6">Loading…</main>}>
      <AnalysisView />
    </Suspense>
  );
}