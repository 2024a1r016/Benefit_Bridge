"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import { getToken } from "@/lib/auth";
import type { SchemeSummary } from "@/lib/types";
import VerificationBadge from "@/components/VerificationBadge";

type Saved = {
  id: number;
  scheme_id: number;
  created_at: string;
  scheme: SchemeSummary;
};

export default function SavedPage() {
  const [items, setItems] = useState<Saved[] | null>(null);
  const [loggedIn, setLoggedIn] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      if (!getToken()) {
        setLoggedIn(false);
        return;
      }
      try {
        const data = await api<Saved[]>("/saved-schemes");
        if (!cancelled) setItems(data);
      } catch (e) {
        if (cancelled) return;
        if (e instanceof ApiError && e.status === 401) setLoggedIn(false);
        else setError(e instanceof Error ? e.message : "Something went wrong.");
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  async function remove(schemeId: number) {
    setBusyId(schemeId);
    setError("");
    try {
      await api(`/saved-schemes/${schemeId}`, { method: "DELETE" });
      setItems((list) => (list ?? []).filter((s) => s.scheme_id !== schemeId));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not remove.");
    } finally {
      setBusyId(null);
    }
  }

  if (!loggedIn)
    return (
      <p>
        Please{" "}
        <Link href="/login" className="text-blue-700 underline">
          log in
        </Link>{" "}
        to see your saved schemes.
      </p>
    );

  return (
    <div className="mx-auto max-w-3xl">
      <h1 className="text-2xl font-bold">Saved schemes</h1>
      <p className="mt-1 text-sm text-slate-600">
        Your personal shortlist. Open a scheme to review its documents and
        official links.
      </p>

      {error && <p className="mt-3 text-sm text-red-700">{error}</p>}

      {items === null && !error && (
        <div className="mt-4 space-y-3">
          <div className="skeleton h-24" />
          <div className="skeleton h-24" />
        </div>
      )}

      {items !== null && items.length === 0 && (
        <div className="mt-4 rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center">
          <p className="font-medium">No saved schemes yet</p>
          <p className="mt-1 text-sm text-slate-600">
            Open a scheme and click &quot;Save this scheme&quot; to add it here.
          </p>
          <Link
            href="/schemes"
            className="mt-4 inline-block rounded-lg bg-blue-700 px-4 py-2 text-sm font-medium text-white hover:bg-blue-800"
          >
            Browse schemes
          </Link>
        </div>
      )}

      <div className="mt-4 space-y-3">
        {(items ?? []).map((s) => (
          <div
            key={s.id}
            className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
          >
            <div className="flex items-start justify-between gap-3">
              <Link
                href={`/schemes/${s.scheme_id}`}
                className="font-semibold text-blue-800 hover:underline"
              >
                {s.scheme.name}
              </Link>
              <VerificationBadge status={s.scheme.verification_status} />
            </div>
            <p className="mt-1 text-xs text-slate-500">
              {s.scheme.category.replace(/_/g, " ")} · {s.scheme.level}
            </p>
            <p className="mt-2 text-sm">{s.scheme.short_description}</p>
            <div className="mt-3 flex gap-3 text-sm">
              <Link
                href={`/schemes/${s.scheme_id}`}
                className="text-blue-700 underline"
              >
                View details
              </Link>
              <button
                onClick={() => remove(s.scheme_id)}
                disabled={busyId === s.scheme_id}
                className="text-red-700 underline disabled:opacity-60"
              >
                {busyId === s.scheme_id ? "Removing..." : "Remove"}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
