"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { type FormEvent, useState } from "react";
import GoogleButton from "@/components/GoogleButton";
import IllustrationMore from "@/components/IllustrationMore";
import { api } from "@/lib/api";
import { setToken } from "@/lib/auth";
import type { TokenOut } from "@/lib/types";

const inputClass =
  "w-full rounded-lg border border-orange-200 bg-white px-3 py-2.5 text-gray-900 shadow-sm focus:border-orange-600 focus:outline-none focus:ring-2 focus:ring-orange-200";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const data = await api<TokenOut>("/auth/login", {
        method: "POST",
        body: { email, password },
        auth: false,
      });
      setToken(data.access_token);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl overflow-hidden rounded-3xl border border-orange-100 bg-white shadow-lg md:grid md:grid-cols-2">
      <div className="hidden bg-gradient-to-br from-orange-100 to-amber-50 p-6 md:flex md:flex-col md:justify-center">
        <IllustrationMore
          name="welcome"
          className="aspect-[4/3] w-full overflow-hidden rounded-2xl shadow-md ring-4 ring-white"
        />
        <p className="mt-4 text-center font-serif text-lg text-orange-900">
          Welcome back
        </p>
        <p className="text-center text-sm text-gray-600">
          Pick up where you left off.
        </p>
      </div>

      <div className="space-y-6 p-6 sm:p-8">
        <div>
          <h1 className="text-2xl font-bold">Log in</h1>
          <p className="mt-1 text-sm text-gray-600">
            Use the email and password you registered with.
          </p>
        </div>
        <form onSubmit={onSubmit} className="space-y-4">
          <div className="space-y-1">
            <label htmlFor="email" className="text-sm font-medium">
              Email
            </label>
            <input
              id="email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={inputClass}
            />
          </div>
          <div className="space-y-1">
            <label htmlFor="password" className="text-sm font-medium">
              Password
            </label>
            <input
              id="password"
              type="password"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={inputClass}
            />
          </div>
          {error && (
            <p className="rounded-lg border border-red-300 bg-red-50 p-2 text-sm text-red-800">
              {error}
            </p>
          )}
          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-lg bg-orange-700 px-4 py-2.5 font-medium text-white shadow-sm transition hover:bg-orange-800 disabled:opacity-60"
          >
            {busy ? "Logging in..." : "Log in"}
          </button>
        </form>
        <GoogleButton />
        <p className="text-sm text-gray-600">
          New here?{" "}
          <Link href="/register" className="font-medium text-orange-800 underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
