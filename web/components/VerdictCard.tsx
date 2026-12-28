import type { Analysis } from "@/lib/api";

export default function VerdictCard({ a }: { a: Analysis }) {
  const fake = a.verdict === "fake";
  const pct = Math.round((a.confidence ?? 0) * 100);
  return (
    <div className={`rounded-xl border-2 p-6 ${fake ? "border-red-500 bg-red-50 text-red-900" : "border-green-500 bg-green-50 text-green-900"}`}>
      <div className="text-3xl font-bold">{fake ? "Fake" : "Authentic"}</div>
      <div className="mt-1 text-lg">{pct}% confidence</div>
      <dl className="mt-4 grid grid-cols-[auto_1fr] gap-x-3 text-sm">
        <dt className="font-medium">File</dt><dd className="break-all">{a.filename}</dd>
        <dt className="font-medium">Model</dt><dd>{a.model_version}</dd>
      </dl>
    </div>
  );
}