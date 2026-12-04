"use client";

import Link from "next/link";
import { useRef, useState } from "react";
import Illustration, { type ArtName } from "@/components/Illustration";
import SchemeArt from "@/components/SchemeArt";
import VerificationBadge from "@/components/VerificationBadge";
import { api } from "@/lib/api";
import type { SchemePage, SchemeSummary, SearchResponse } from "@/lib/types";

// Same hand-picked cut-off as the schemes page and the AI Agent.
const MIN_SIMILARITY = 0.45;

const PERSONAS: { key: string; label: string; art: ArtName; query: string }[] = [
  { key: "student", label: "A student", art: "student", query: "scholarship for students" },
  { key: "farmer", label: "A farmer", art: "farmer", query: "money for farmers" },
  { key: "senior", label: "A senior citizen", art: "senior", query: "pension for old age" },
  { key: "jobseeker", label: "Looking for work", art: "work", query: "help for unemployed young people" },
  { key: "business", label: "Starting a business", art: "entrepreneur", query: "loan for small business" },
  { key: "family", label: "A family", art: "family", query: "health insurance for poor families" },
];

type Persona = (typeof PERSONAS)[number];

type View =
  | { kind: "idle" }
  | { kind: "loading" }
  | { kind: "results"; title: string; schemes: SchemeSummary[] }
  | { kind: "spotlight"; scheme: SchemeSummary }
  | { kind: "error"; message: string };

function MiniCard({ scheme }: { scheme: SchemeSummary }) {
  return (
    <Link
      href={`/schemes/${scheme.id}`}
      className="group block overflow-hidden rounded-2xl border border-orange-100 bg-white shadow-sm transition hover:-translate-y-1 hover:shadow-lg"
    >
      <div className="overflow-hidden">
        <SchemeArt
          category={scheme.category}
          className="aspect-[4/3] w-full transition duration-500 group-hover:scale-105"
        />
      </div>
      <div className="space-y-2 p-4">
        <p className="font-semibold text-orange-900 group-hover:underline">
          {scheme.name}
        </p>
        <VerificationBadge status={scheme.verification_status} />
        <p className="line-clamp-2 text-sm text-gray-600">
          {scheme.short_description}
        </p>
      </div>
    </Link>
  );
}

export default function QuickFinder() {
  const [active, setActive] = useState<string | null>(null);
  const [view, setView] = useState<View>({ kind: "idle" });
  const requestId = useRef(0);
  const lastSpotlight = useRef<number | null>(null);

  async function pickPersona(persona: Persona) {
    const id = ++requestId.current; // ignore answers from older clicks
    setActive(persona.key);
    setView({ kind: "loading" });
    try {
      const result = await api<SearchResponse>("/search", {
        method: "POST",
        body: { query: persona.query, limit: 3 },
        auth: false,
      });
      if (id !== requestId.current) return;
      const close = result.hits
        .filter((hit) => hit.similarity >= MIN_SIMILARITY)
        .map((hit) => hit.scheme);
      setView({ kind: "results", title: persona.label, schemes: close });
    } catch (err) {
      if (id !== requestId.current) return;
      setView({
        kind: "error",
        message: err instanceof Error ? err.message : "Something went wrong",
      });
    }
  }

  async function surprise() {
    const id = ++requestId.current;
    setActive("surprise");
    setView({ kind: "loading" });
    try {
      const page = await api<SchemePage>("/schemes?page_size=50", { auth: false });
      if (id !== requestId.current) return;
      if (page.items.length === 0) {
        setView({ kind: "results", title: "Surprise", schemes: [] });
        return;
      }
      // Avoid showing the same scheme twice in a row when there is a choice.
      const others = page.items.filter((s) => s.id !== lastSpotlight.current);
      const pool = others.length > 0 ? others : page.items;
      const pick = pool[Math.floor(Math.random() * pool.length)];
      lastSpotlight.current = pick.id;
      setView({ kind: "spotlight", scheme: pick });
    } catch (err) {
      if (id !== requestId.current) return;
      setView({
        kind: "error",
        message: err instanceof Error ? err.message : "Something went wrong",
      });
    }
  }

  return (
    <section className="rounded-3xl border border-orange-100 bg-white/80 p-5 shadow-sm sm:p-8">
      <h2 className="text-2xl font-bold">Who are you looking for help as?</h2>
      <p className="mt-1 text-gray-600">
        Tap one and we search our database for the closest schemes.
      </p>

      <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {PERSONAS.map((persona) => (
          <button
            key={persona.key}
            type="button"
            aria-pressed={active === persona.key}
            onClick={() => pickPersona(persona)}
            className={`group overflow-hidden rounded-2xl border bg-white text-left shadow-sm transition hover:-translate-y-1 hover:shadow-md ${
              active === persona.key
                ? "border-orange-500 ring-2 ring-orange-200"
                : "border-orange-100"
            }`}
          >
            <Illustration
              name={persona.art}
              className="aspect-[4/3] w-full transition duration-500 group-hover:scale-105"
            />
            <span className="block px-3 py-2 text-sm font-medium text-gray-800">
              {persona.label}
            </span>
          </button>
        ))}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={surprise}
          className="btn-press rounded-xl bg-green-700 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-green-800"
        >
          Surprise me
        </button>
        <span className="text-xs text-gray-500">
          Shows a random scheme to explore. It is not a recommendation for you.
        </span>
      </div>

      <div className="mt-6 min-h-8" aria-live="polite">
        {view.kind === "loading" && (
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="skeleton h-64" />
            <div className="skeleton hidden h-64 sm:block" />
            <div className="skeleton hidden h-64 sm:block" />
          </div>
        )}

        {view.kind === "error" && (
          <p className="rounded-xl border border-red-300 bg-red-50 p-3 text-red-800">
            {view.message}
          </p>
        )}

        {view.kind === "results" && (
          <div className="space-y-3">
            {view.schemes.length === 0 ? (
              <p className="rounded-xl border border-orange-100 bg-orange-50 p-4 text-gray-700">
                No close match found in our database yet. Try another card, or{" "}
                <Link href="/schemes" className="font-medium text-orange-800 underline">
                  browse all schemes
                </Link>
                .
              </p>
            ) : (
              <>
                <p className="font-semibold">Closest matches for: {view.title}</p>
                <div className="grid gap-4 sm:grid-cols-3">
                  {view.schemes.map((scheme) => (
                    <MiniCard key={scheme.id} scheme={scheme} />
                  ))}
                </div>
                <p className="text-xs text-gray-500">
                  Closest by meaning, not an eligibility check. Log in and
                  create a profile to see why a scheme may or may not fit.
                </p>
              </>
            )}
          </div>
        )}

        {view.kind === "spotlight" && (
          <div className="space-y-3">
            <p className="font-semibold">Scheme spotlight</p>
            <div className="max-w-xl">
              <MiniCard scheme={view.scheme} />
            </div>
            <p className="text-xs text-gray-500">
              Click Surprise me again for another one.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
