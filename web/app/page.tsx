"use client";
import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { getToken, uploadFile } from "@/lib/api";
import error from "next/dist/api/error";
import Link from "next/link";

const ALLOWED = [".mp4", ".mov", ".avi", ".jpg", ".jpeg", ".png"];
const MAX_BYTES = 100 * 1024 * 1024;

export default function Home() {
  const router = useRouter();
  const input = useRef<HTMLInputElement>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [over, setOver] = useState(false);

  useEffect(() => {
    if (!getToken()) router.replace("/login");
  }, [router]);

  async function handle(file: File) {
    setError(null);
    const dot = file.name.lastIndexOf(".");
    const ext = dot >= 0 ? file.name.slice(dot).toLowerCase() : "";
    if (!ALLOWED.includes(ext)) return setError(`Unsupported format. Allowed: ${ALLOWED.join(" ")}`);
    if (file.size > MAX_BYTES) return setError("File too large. Maximum size is 100 MB");
    setBusy(true);
    try {
      const { id } = await uploadFile(file);
      router.push(`/analysis/${id}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-xl p-6">
      <h1 className="mb-4 text-2xl font-bold">Deepfake detector</h1>
      <div
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => { e.preventDefault(); setOver(false); const f = e.dataTransfer.files[0]; if (f) handle(f); }}
        onClick={() => input.current?.click()}
        className={`cursor-pointer rounded-xl border-2 border-dashed p-10 text-center ${over ? "border-blue-500 bg-blue-50" : "border-gray-300"}`}
      >
        {busy ? "Uploading…" : "Drop a video or image here, or click to choose a file"}
        <input ref={input} type="file" accept="video/*,image/*" className="hidden"
          onChange={(e) => { const f = e.target.files?.[0]; if (f) handle(f); }} />
      </div>
      {error && <p role="alert" className="mt-3 text-red-600">{error}</p>}
    </main>
  );
}