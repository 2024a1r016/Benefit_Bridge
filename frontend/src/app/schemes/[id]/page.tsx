"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { api, ApiError } from "@/lib/api";
import { getToken } from "@/lib/auth";
import type { SchemeDetail } from "@/lib/types";
import VerificationBadge from "@/components/VerificationBadge";

function idsOf(data: unknown): number[] {
  let list: unknown[] = [];
  if (Array.isArray(data)) list = data;
  else if (
    data &&
    typeof data === "object" &&
    "items" in data &&
    Array.isArray((data as { items: unknown[] }).items)
  ) {
    list = (data as { items: unknown[] }).items;
  }
  return list.map((x) => (x as { scheme_id: number }).scheme_id);
}

function SchemeDetailInner() {
  const params = useParams<{ id: string }>();
  const id = Number(params.id);

  const [scheme, setScheme] = useState<SchemeDetail | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [loggedIn, setLoggedIn] = useState(false);
  const [saved, setSaved] = useState(false);
  const [tracking, setTracking] = useState(false);
  const [busy, setBusy] = useState(false);
  const [trackBusy, setTrackBusy] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const data = await api<SchemeDetail>(`/schemes/${id}`, { auth: false });
        if (cancelled) return;
        setScheme(data);
      } catch (e) {
        if (cancelled) return;
        setError(
          e instanceof ApiError && e.status === 404
            ? "Scheme not found."
            : e instanceof Error
            ? e.message
            : "Something went wrong."
        );
      } finally {
        if (!cancelled) setLoading(false);
      }

      if (getToken()) {
        setLoggedIn(true);
        try {
          const list = await api<unknown>("/saved-schemes");
          if (!cancelled) setSaved(idsOf(list).includes(id));
        } catch {
          // Not critical: the button simply starts as "not saved".
        }
        try {
          const apps = await api<unknown>("/applications");
          if (!cancelled) setTracking(idsOf(apps).includes(id));
        } catch {
          // Not critical: the button simply starts as "not tracking".
        }
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [id]);

  function fail(e: unknown) {
    if (e instanceof ApiError && e.status === 401)
      setMessage("Your session expired. Please log in again.");
    else setMessage(e instanceof Error ? e.message : "Could not update.");
  }

  async function toggleSave() {
    setBusy(true);
    setMessage("");
    try {
      if (saved) {
        await api(`/saved-schemes/${id}`, { method: "DELETE" });
        setSaved(false);
      } else {
        await api("/saved-schemes", { method: "POST", body: { scheme_id: id } });
        setSaved(true);
      }
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) setSaved(true);
      else if (e instanceof ApiError && e.status === 404) setSaved(false);
      else fail(e);
    } finally {
      setBusy(false);
    }
  }

  async function startTracking() {
    setTrackBusy(true);
    setMessage("");
    try {
      await api("/applications", {
        method: "POST",
        body: { scheme_id: id, status: "interested" },
      });
      setTracking(true);
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) setTracking(true);
      else fail(e);
    } finally {
      setTrackBusy(false);
    }
  }

  if (loading) {
    return (
      <div className="mx-auto max-w-3xl space-y-3">
        <div className="skeleton h-8 w-2/3" />
        <div className="skeleton h-5 w-1/3" />
        <div className="skeleton h-32" />
      </div>
    );
  }

  if (error || !scheme)
    return (
      <div className="mx-auto max-w-3xl">
        <p className="text-red-700">{error || "Scheme not found."}</p>
        <Link href="/schemes" className="text-blue-700 underline">
          Back to schemes
        </Link>
      </div>
    );

  const unverified = scheme.verification_status !== "verified";
  const card = "mt-4 rounded-xl border border-slate-200 bg-white p-5 shadow-sm";

  return (
    <div className="mx-auto max-w-3xl">
      <Link href="/schemes" className="text-sm text-blue-700 underline">
        ← All schemes
      </Link>

      <div className="mt-3 flex items-start justify-between gap-4">
        <h1 className="text-2xl font-bold">{scheme.name}</h1>
        <VerificationBadge status={scheme.verification_status} />
      </div>
      <p className="mt-1 text-sm text-slate-600">
        {scheme.category.replace(/_/g, " ")} · {scheme.level}
        {scheme.department ? ` · ${scheme.department}` : ""}
      </p>

      {unverified && (
        <div className="mt-4 rounded-xl border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
          This record has not been checked against the official source yet.
          Treat the details as a starting point and confirm everything on the
          official website before applying.
        </div>
      )}

      <p className="mt-4 text-lg">{scheme.short_description}</p>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        {loggedIn ? (
          <>
            <button
              onClick={toggleSave}
              disabled={busy}
              className="rounded-lg bg-blue-700 px-4 py-2 text-white transition hover:bg-blue-800 disabled:opacity-60"
            >
              {busy ? "Please wait..." : saved ? "Saved ✓ (click to remove)" : "Save this scheme"}
            </button>
            {tracking ? (
              <Link
                href="/applications"
                className="rounded-lg border border-green-300 bg-green-50 px-4 py-2 text-green-800"
              >
                Tracking ✓ (view in Tracker)
              </Link>
            ) : (
              <button
                onClick={startTracking}
                disabled={trackBusy}
                className="rounded-lg border border-blue-300 bg-white px-4 py-2 text-blue-800 transition hover:bg-blue-50 disabled:opacity-60"
              >
                {trackBusy ? "Please wait..." : "Track this scheme"}
              </button>
            )}
          </>
        ) : (
          <p className="text-sm text-slate-600">
            <Link href="/login" className="text-blue-700 underline">
              Log in
            </Link>{" "}
            to save or track this scheme.
          </p>
        )}
      </div>
      {message && <p className="mt-2 text-sm text-red-700">{message}</p>}

      {scheme.detailed_benefits && (
        <section className={card}>
          <h2 className="text-lg font-semibold">Benefits</h2>
          <p className="mt-1">{scheme.detailed_benefits}</p>
        </section>
      )}

      {scheme.eligibility_text && (
        <section className={card}>
          <h2 className="text-lg font-semibold">Eligibility (as recorded)</h2>
          <p className="mt-1">{scheme.eligibility_text}</p>
        </section>
      )}

      {scheme.rules.length > 0 && (
        <section className={card}>
          <h2 className="text-lg font-semibold">Checkable criteria</h2>
          <ul className="mt-1 list-disc pl-5">
            {scheme.rules.map((r) => (
              <li key={r.id}>
                {r.description}
                {!r.is_mandatory && " (optional)"}
              </li>
            ))}
          </ul>
        </section>
      )}

      {scheme.documents.length > 0 && (
        <section className={card}>
          <h2 className="text-lg font-semibold">Documents usually needed</h2>
          <ul className="mt-1 list-disc pl-5">
            {scheme.documents.map((d) => (
              <li key={d.id}>
                {d.name}
                {d.description ? `: ${d.description}` : ""}
                {!d.is_mandatory && " (if asked)"}
              </li>
            ))}
          </ul>
        </section>
      )}

      {scheme.application_procedure && (
        <section className={card}>
          <h2 className="text-lg font-semibold">How to apply</h2>
          <p className="mt-1">{scheme.application_procedure}</p>
        </section>
      )}

      <section className={card}>
        <h2 className="text-lg font-semibold">Official links</h2>
        <ul className="mt-1 list-disc pl-5">
          {scheme.application_url && (
            <li>
              <a
                href={scheme.application_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-700 underline"
              >
                Official application page
              </a>
            </li>
          )}
          {scheme.info_url && scheme.info_url !== scheme.application_url && (
            <li>
              <a
                href={scheme.info_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-700 underline"
              >
                Official information page
              </a>
            </li>
          )}
          {scheme.sources.map((s) => (
            <li key={s.id}>
              <a
                href={s.url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-700 underline"
              >
                {s.title}
              </a>
            </li>
          ))}
        </ul>
        <p className="mt-2 text-xs text-slate-500">
          This app only tracks your interest. It never submits applications to
          any government site.
        </p>
      </section>

      <p className="mt-6 text-xs text-slate-500">
        Last verified: {scheme.last_verified_date ?? "never"} · Source:{" "}
        {scheme.data_source ?? "not recorded"}
      </p>
    </div>
  );
}

export default function SchemeDetailPage() {
  return (
    <Suspense fallback={<div className="skeleton mx-auto h-40 max-w-3xl" />}>
      <SchemeDetailInner />
    </Suspense>
  );
}
