"use client";
import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { login, register, setToken } from "@/lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await register(email, password);
      const { access_token } = await login(email, password);
      setToken(access_token);
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto max-w-sm p-6">
      <h1 className="mb-4 text-2xl font-bold">Register</h1>
      <form onSubmit={submit} className="space-y-3">
        <div>
          <label htmlFor="email" className="block text-sm font-medium">Email</label>
          <input id="email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded border p-2" />
        </div>
        <div>
          <label htmlFor="password" className="block text-sm font-medium">Password (8 to 72 characters)</label>
          <input id="password" type="password" required minLength={8} maxLength={72} value={password}
            onChange={(e) => setPassword(e.target.value)} className="w-full rounded border p-2" />
        </div>
        {error && <p role="alert" className="text-red-600">{error}</p>}
        <button disabled={busy} className="w-full rounded bg-gray-900 p-2 text-white disabled:opacity-50">
          {busy ? "Creating account…" : "Register"}
        </button>
      </form>
      <p className="mt-4 text-sm">Already registered? <Link href="/login" className="underline">Log in</Link></p>
    </main>
  );
}