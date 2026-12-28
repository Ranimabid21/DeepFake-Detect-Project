"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearToken } from "@/lib/api";

export default function NavBar() {
  const path = usePathname();
  const router = useRouter();
  if (path === "/login" || path === "/register") return null;
  return (
    <nav className="flex gap-4 border-b p-3">
      <Link href="/" className="font-medium">Upload</Link>
      <Link href="/history" className="font-medium">History</Link>
      <button onClick={() => { clearToken(); router.push("/login"); }} className="ml-auto underline">Logout</button>
    </nav>
  );
}