"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import { getToken } from "@/lib/auth";
import VerificationBadge from "@/components/VerificationBadge";

type Item = {
  scheme_id: number;
  slug: string;
  name: string;
  short_description: string;
  category: string;
  level: string;
  verification_status: string;
  last_verified_date: string | null;
  application_url: string | null;
  info_url: string | null;
  eligibility_status: string;
  eligibility_summary: string;
  met: string[];
  not_met: string[];
  missing_info: string[];
  relevance_score: number;
  score_reasons: string[];
  required_documents: string[];
};

type Page = {
  items: Item[];
  total: number;
  page: number;
  page_size: number;
  profile_complete: boolean;
  score_note: string;
  disclaimer: string;
};

const STATUS_LABEL: Record<string, string> = {
  appears_eligible: "Appears eligible based on the information provided",
  needs_more_info: "Potentially eligible: more information needed",
  likely_ineligible: "Likely ineligible based on known criteria",
  cannot_determine: "Eligibility cannot be determined",
};

const STATUS_STYLE: Record<string, string> = {
  appears_eligible: "bg-green-100 text-green-800 border-green-300",
  needs_more_info: "bg-blue-100 text-blue-800 border-blue-300",
  likely_ineligible: "bg-red-100 text-red-800 border-red-300",
  cannot_determine: "bg-gray-100 text-gray-700 border-gray-300",
};

function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`inline-block rounded border px-2 py-0.5 text-xs font-medium ${
        STATUS_STYLE[status] ?? STATUS_STYLE.cannot_determine
      }`}
    >
      {STATUS_LABEL[status] ?? status}
    </span>
  );
}

function List({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <div className="mt-2">
      <p className="text-sm font-medium">{title}</p>
      <ul className="list-disc pl-5 text-sm text-gray-700">
        {items.map((t, i) => (
          <li key={i}>{t}</li>
        ))}
      </ul>
    </div>
  );
}

export default function RecommendationsPage() {
  const [data, setData] = useState<Page | null>(null);
  const [loading, setLoading] = useState(true);
  const [loggedIn, setLoggedIn] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      if (!getToken()) {
        setLoggedIn(false);
        setLoading(false);
        return;
      }
      try {
        const result = await api<Page>("/recommendations", {
          method: "POST",
          body: {},
        });
        if (!cancelled) setData(result);
      } catch (e) {
        if (cancelled) return;
        if (e instanceof ApiError && e.status === 401) setLoggedIn(false);
        else setError(e instanceof Error ? e.message : "Something went wrong.");
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) return <p className="p-6 text-gray-600">Loading...</p>;

  if (!loggedIn)
    return (
      <div className="mx-auto max-w-3xl p-6">
        <p>
          Please{" "}
          <Link href="/login" className="text-blue-700 underline">
            log in
          </Link>{" "}
          to see matches for your profile.
        </p>
      </div>
    );

  if (error)
    return (
      <div className="mx-auto max-w-3xl p-6">
        <p className="text-red-700">{error}</p>
      </div>
    );

  if (!data) return null;

  return (
    <div className="mx-auto max-w-3xl p-6">
      <h1 className="text-2xl font-bold">Your scheme matches</h1>

      <div className="mt-3 rounded border border-blue-200 bg-blue-50 p-3 text-sm text-blue-900">
        These results compare your profile with each scheme&apos;s recorded
        criteria. Information you left blank is never treated as met, and it
        never makes you ineligible: it is listed as missing. {data.disclaimer}
      </div>

      {!data.profile_complete && (
        <div className="mt-3 rounded border border-amber-300 bg-amber-50 p-3 text-sm text-amber-900">
          Your profile is incomplete, so many results say more information is
          needed.{" "}
          <Link href="/profile" className="underline">
            Complete your profile
          </Link>
          .
        </div>
      )}

      <p className="mt-3 text-sm text-gray-600">{data.total} schemes checked.</p>

      <div className="mt-4 space-y-4">
        {data.items.map((item) => (
          <div key={item.scheme_id} className="rounded border border-gray-200 p-4">
            <div className="flex items-start justify-between gap-3">
              <Link
                href={`/schemes/${item.scheme_id}`}
                className="text-lg font-semibold text-blue-800 hover:underline"
              >
                {item.name}
              </Link>
              <VerificationBadge status={item.verification_status} />
            </div>
            <p className="mt-1 text-sm text-gray-600">
              {item.category.replace(/_/g, " ")} · {item.level}
            </p>
            <p className="mt-2 text-sm">{item.short_description}</p>

            <div className="mt-3">
              <StatusBadge status={item.eligibility_status} />
              <p className="mt-1 text-sm text-gray-700">{item.eligibility_summary}</p>
            </div>

            <List title="Criteria that appear satisfied" items={item.met} />
            <List title="Criteria not satisfied" items={item.not_met} />
            <List title="Information still missing" items={item.missing_info} />
            <List title="Documents usually needed" items={item.required_documents} />

            <p className="mt-3 text-xs text-gray-500">
              Relevance score {item.relevance_score} (ordering only, not a chance
              of being eligible): {item.score_reasons.join("; ")}
            </p>

            {item.verification_status !== "verified" && (
              <p className="mt-1 text-xs text-amber-800">
                This record is not yet verified, so it can never show
                &quot;appears eligible&quot;. Confirm on the official site.
              </p>
            )}

            <div className="mt-2 flex gap-4 text-sm">
              {item.application_url && (
                <a
                  href={item.application_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-700 underline"
                >
                  Official application page
                </a>
              )}
              {item.info_url && item.info_url !== item.application_url && (
                <a
                  href={item.info_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-700 underline"
                >
                  Official information page
                </a>
              )}
            </div>
          </div>
        ))}
      </div>

      <p className="mt-6 text-xs text-gray-500">{data.score_note}</p>
    </div>
  );
}
