"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import { getToken } from "@/lib/auth";
import type { SchemeSummary } from "@/lib/types";
import VerificationBadge from "@/components/VerificationBadge";

type Application = {
  id: number;
  scheme_id: number;
  status: string;
  notes: string | null;
  applied_on: string | null;
  created_at: string;
  scheme: SchemeSummary;
};

const STATUSES: [string, string][] = [
  ["interested", "Interested"],
  ["preparing_documents", "Preparing documents"],
  ["applied", "Applied"],
  ["approved", "Approved"],
  ["rejected", "Rejected"],
];

const STATUS_STYLE: Record<string, string> = {
  interested: "bg-slate-100 text-slate-700 border-slate-300",
  preparing_documents: "bg-amber-100 text-amber-900 border-amber-300",
  applied: "bg-blue-100 text-blue-800 border-blue-300",
  approved: "bg-green-100 text-green-800 border-green-300",
  rejected: "bg-red-100 text-red-800 border-red-300",
};

export default function TrackerPage() {
  const [items, setItems] = useState<Application[] | null>(null);
  const [loggedIn, setLoggedIn] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);
  const [notesDraft, setNotesDraft] = useState<Record<number, string>>({});
  const [savedNote, setSavedNote] = useState<number | null>(null);
  const [today, setToday] = useState('');

  useEffect(() => {
    setToday(new Date().toISOString().slice(0, 10));
  }, []);

  useEffect(() => {
    let cancelled = false;
    async function load() {
      if (!getToken()) {
        setLoggedIn(false);
        return;
      }
      try {
        const data = await api<Application[]>("/applications");
        if (cancelled) return;
        setItems(data);
        const drafts: Record<number, string> = {};
        data.forEach((a) => (drafts[a.id] = a.notes ?? ""));
        setNotesDraft(drafts);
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

  async function update(id: number, changes: Record<string, unknown>) {
    setBusyId(id);
    setError("");
    try {
      const updated = await api<Application>(`/applications/${id}`, {
        method: "PATCH",
        body: changes,
      });
      setItems((list) => (list ?? []).map((a) => (a.id === id ? updated : a)));
      if ("notes" in changes) {
        setSavedNote(id);
        setTimeout(() => setSavedNote(null), 1500);
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not update.");
    } finally {
      setBusyId(null);
    }
  }

  async function remove(id: number) {
    if (!window.confirm("Stop tracking this scheme?")) return;
    setBusyId(id);
    setError("");
    try {
      await api(`/applications/${id}`, { method: "DELETE" });
      setItems((list) => (list ?? []).filter((a) => a.id !== id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not delete.");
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
        to use the tracker.
      </p>
    );

  return (
    <div className="mx-auto max-w-3xl">
      <h1 className="text-2xl font-bold">Application tracker</h1>
      <div className="mt-3 rounded-xl border border-blue-200 bg-blue-50 p-3 text-sm text-blue-900">
        This is your personal tracker only. It never submits anything to a
        government site. Apply on the official website, then record your
        progress here.
      </div>

      {error && <p className="mt-3 text-sm text-red-700">{error}</p>}

      {items === null && !error && (
        <div className="mt-4 space-y-3">
          <div className="skeleton h-40" />
          <div className="skeleton h-40" />
        </div>
      )}

      {items !== null && items.length === 0 && (
        <div className="mt-4 rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center">
          <p className="font-medium">You are not tracking any schemes yet</p>
          <p className="mt-1 text-sm text-slate-600">
            Open a scheme and click &quot;Track this scheme&quot; to follow your
            progress here.
          </p>
          <Link
            href="/schemes"
            className="mt-4 inline-block rounded-lg bg-blue-700 px-4 py-2 text-sm font-medium text-white hover:bg-blue-800"
          >
            Browse schemes
          </Link>
        </div>
      )}

      <div className="mt-4 space-y-4">
        {(items ?? []).map((a) => (
          <div
            key={a.id}
            className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
          >
            <div className="flex items-start justify-between gap-3">
              <Link
                href={`/schemes/${a.scheme_id}`}
                className="font-semibold text-blue-800 hover:underline"
              >
                {a.scheme.name}
              </Link>
              <VerificationBadge status={a.scheme.verification_status} />
            </div>
            <p className="mt-1 text-xs text-slate-500">
              {a.scheme.category.replace(/_/g, " ")} · {a.scheme.level}
            </p>

            <div className="mt-3 grid gap-3 sm:grid-cols-2">
              <div>
                <label className="block text-sm font-medium">Status</label>
                <select
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2 text-sm"
                  value={a.status}
                  disabled={busyId === a.id}
                  onChange={(e) => update(a.id, { status: e.target.value })}
                >
                  {STATUSES.map(([v, t]) => (
                    <option key={v} value={v}>
                      {t}
                    </option>
                  ))}
                </select>
                <span
                  className={`mt-2 inline-block rounded border px-2 py-0.5 text-xs font-medium ${
                    STATUS_STYLE[a.status] ?? STATUS_STYLE.interested
                  }`}
                >
                  {STATUSES.find(([v]) => v === a.status)?.[1] ?? a.status}
                </span>
              </div>

              <div>
                <label className="block text-sm font-medium">Applied on (optional)</label>
                <input
                  type="date"
                  max={today}
                  className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2 text-sm"
                  value={a.applied_on ?? ""}
                  disabled={busyId === a.id}
                  onChange={(e) =>
                    update(a.id, { applied_on: e.target.value || null })
                  }
                />
              </div>
            </div>

            <div className="mt-3">
              <label className="block text-sm font-medium">Notes (optional)</label>
              <textarea
                rows={2}
                maxLength={2000}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white p-2 text-sm"
                value={notesDraft[a.id] ?? ""}
                onChange={(e) =>
                  setNotesDraft((d) => ({ ...d, [a.id]: e.target.value }))
                }
                placeholder="e.g. documents collected, reference number"
              />
              <div className="mt-1 flex items-center gap-3 text-sm">
                <button
                  type="button"
                  disabled={
                    busyId === a.id || (notesDraft[a.id] ?? "") === (a.notes ?? "")
                  }
                  onClick={() =>
                    update(a.id, { notes: (notesDraft[a.id] ?? "").trim() || null })
                  }
                  className="rounded-lg bg-blue-700 px-3 py-1.5 text-white disabled:opacity-50"
                >
                  Save note
                </button>
                {savedNote === a.id && (
                  <span className="text-green-700">Saved.</span>
                )}
              </div>
            </div>

            <div className="mt-3 flex gap-4 text-sm">
              <Link
                href={`/schemes/${a.scheme_id}`}
                className="text-blue-700 underline"
              >
                View details
              </Link>
              <button
                type="button"
                onClick={() => remove(a.id)}
                disabled={busyId === a.id}
                className="text-red-700 underline disabled:opacity-60"
              >
                Stop tracking
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

