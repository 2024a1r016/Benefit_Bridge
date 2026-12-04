"use client";

import Link from "next/link";
import { type FormEvent, useCallback, useEffect, useState } from "react";
import Icon from "@/components/Icon";
import Illustration from "@/components/Illustration";
import SchemeArt from "@/components/SchemeArt";
import VerificationBadge from "@/components/VerificationBadge";
import { VoiceInput } from "@/components/Voice";
import { api } from "@/lib/api";
import type { SchemePage, SchemeSummary, SearchResponse } from "@/lib/types";

// Search hits below this similarity are hidden. A hand-picked cut-off, not a
// probability, and it matches the one used by the AI Agent.
const MIN_SIMILARITY = 0.45;

const EXAMPLES = [
  "help for unemployed young people",
  "pension for old age",
  "health insurance for poor families",
  "scholarship for students",
];

type Row = { scheme: SchemeSummary; similarity?: number };

const pretty = (category: string) => category.replace(/_/g, " ");

export default function SchemesPage() {
  const [query, setQuery] = useState("");
  const [rows, setRows] = useState<Row[]>([]);
  const [categories, setCategories] = useState<string[]>([]);
  const [activeCategory, setActiveCategory] = useState<string | null>(null);
  const [heading, setHeading] = useState("All schemes");
  const [note, setNote] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(true);

  const loadAll = useCallback(async () => {
    setBusy(true);
    setError(null);
    setActiveCategory(null);
    try {
      const page = await api<SchemePage>("/schemes?page_size=50", {
        auth: false,
      });
      setRows(page.items.map((scheme) => ({ scheme })));
      setCategories(Array.from(new Set(page.items.map((s) => s.category))).sort());
      setHeading(`All schemes (${page.total})`);
      setNote(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  async function runSearch(raw: string) {
    const text = raw.trim();
    if (text.length < 2) {
      setQuery("");
      await loadAll();
      return;
    }
    setBusy(true);
    setError(null);
    setActiveCategory(null);
    try {
      const result = await api<SearchResponse>("/search", {
        method: "POST",
        body: { query: text, limit: 10 },
        auth: false,
      });
      const close = result.hits.filter((h) => h.similarity >= MIN_SIMILARITY);
      setRows(close.map((h) => ({ scheme: h.scheme, similarity: h.similarity })));
      setHeading(`Results for "${text}"`);
      setNote(result.note);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setBusy(false);
    }
  }

  function onSubmit(event: FormEvent) {
    event.preventDefault();
    runSearch(query);
  }

  function tryExample(text: string) {
    setQuery(text);
    runSearch(text);
  }

  const visible = activeCategory
    ? rows.filter((r) => r.scheme.category === activeCategory)
    : rows;

  const chip =
    "rounded-full border px-3 py-1 text-sm capitalize transition btn-press";
  const chipIdle =
    "border-orange-200 bg-white text-orange-900 hover:bg-orange-50";
  const chipOn = "border-orange-700 bg-orange-700 text-white shadow-sm";

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Discover schemes</h1>
        <p className="mt-1 text-gray-600">
          Search in plain words. Every result links to its official source.
        </p>
      </div>

      <form onSubmit={onSubmit} className="flex gap-2">
        <div className="relative w-full">
          <span className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-orange-700">
            <Icon name="search" className="h-5 w-5" />
          </span>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder='Try "help for unemployed young people" or "pension for old age"'
            className="w-full rounded-xl border border-orange-200 bg-white py-3 pl-10 pr-3 shadow-sm focus:border-orange-600 focus:outline-none focus:ring-2 focus:ring-orange-200"
          />
        </div>
        <button
          type="submit"
          className="btn-press rounded-xl bg-orange-700 px-5 py-3 font-medium text-white shadow-sm hover:bg-orange-800"
        >
          Search
        </button>
      </form>

      <VoiceInput onText={(text) => { setQuery(text); runSearch(text); }} />

      <div className="flex flex-wrap items-center gap-2">
        <span className="text-sm font-medium text-gray-700">Try:</span>
        {EXAMPLES.map((text) => (
          <button
            key={text}
            type="button"
            onClick={() => tryExample(text)}
            className="btn-press rounded-full border border-green-200 bg-green-50 px-3 py-1 text-sm text-green-900 hover:bg-green-100"
          >
            {text}
          </button>
        ))}
      </div>

      {categories.length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm font-medium text-gray-700">Category:</span>
          <button
            type="button"
            aria-pressed={activeCategory === null}
            onClick={() => setActiveCategory(null)}
            className={`${chip} ${activeCategory === null ? chipOn : chipIdle}`}
          >
            All
          </button>
          {categories.map((category) => (
            <button
              key={category}
              type="button"
              aria-pressed={activeCategory === category}
              onClick={() =>
                setActiveCategory(activeCategory === category ? null : category)
              }
              className={`${chip} ${activeCategory === category ? chipOn : chipIdle}`}
            >
              {pretty(category)}
            </button>
          ))}
        </div>
      )}

      {error && (
        <p className="rounded-xl border border-red-300 bg-red-50 p-3 text-red-800">
          {error}
        </p>
      )}

      <h2 className="text-xl font-semibold">
        {heading}
        {activeCategory && (
          <span className="ml-2 text-base font-normal text-gray-600">
            in {pretty(activeCategory)}: {visible.length}
          </span>
        )}
      </h2>
      {note && <p className="text-sm text-gray-600">{note}</p>}

      {busy ? (
        <div className="space-y-4">
          <div className="skeleton h-36" />
          <div className="skeleton h-36" />
          <div className="skeleton h-36" />
        </div>
      ) : visible.length === 0 && !error ? (
        <div className="flex flex-col items-center gap-4 rounded-2xl border border-orange-100 bg-white p-6 text-center shadow-sm sm:flex-row sm:text-left">
          <Illustration
            name="student"
            className="aspect-[4/3] w-44 shrink-0 overflow-hidden rounded-2xl"
          />
          <div>
            <p className="font-semibold">
              {activeCategory
                ? "Nothing in this category here"
                : "No close match found"}
            </p>
            <p className="mt-1 text-sm text-gray-600">
              {activeCategory
                ? "Try another category, or clear the filter."
                : "Nothing in our database is close to that. Try different words."}
            </p>
            <button
              onClick={activeCategory ? () => setActiveCategory(null) : loadAll}
              className="btn-press mt-3 rounded-lg bg-orange-700 px-4 py-2 text-sm font-medium text-white hover:bg-orange-800"
            >
              {activeCategory ? "Clear the filter" : "Show all schemes"}
            </button>
          </div>
        </div>
      ) : (
        <ul className="space-y-4">
          {visible.map(({ scheme, similarity }) => (
            <li
              key={scheme.id}
              className="group overflow-hidden rounded-2xl border border-orange-100 bg-white shadow-sm transition hover:-translate-y-1 hover:shadow-lg sm:flex"
            >
              <Link
                href={`/schemes/${scheme.id}`}
                aria-label={scheme.name}
                className="block overflow-hidden sm:shrink-0"
              >
                <SchemeArt
                  category={scheme.category}
                  className="aspect-[4/3] w-full transition duration-500 group-hover:scale-105 sm:w-56"
                />
              </Link>
              <div className="flex-1 p-4">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <Link
                    href={`/schemes/${scheme.id}`}
                    className="text-lg font-semibold text-orange-900 hover:underline"
                  >
                    {scheme.name}
                  </Link>
                  <VerificationBadge status={scheme.verification_status} />
                </div>
                <p className="mt-1 text-sm text-gray-700">
                  {scheme.short_description}
                </p>
                <div className="mt-3 flex flex-wrap items-center gap-2 text-xs">
                  <span className="rounded-full bg-orange-100 px-2.5 py-0.5 font-medium capitalize text-orange-900">
                    {pretty(scheme.category)}
                  </span>
                  <span className="rounded-full bg-green-100 px-2.5 py-0.5 font-medium capitalize text-green-800">
                    {scheme.level}
                  </span>
                  {similarity !== undefined && (
                    <span className="text-gray-500">
                      match score {similarity.toFixed(2)} (closeness of
                      meaning, not eligibility)
                    </span>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
