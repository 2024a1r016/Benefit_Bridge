"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { ApiError, api } from "@/lib/api";
import { getToken } from "@/lib/auth";
import type { Dashboard, UserOut } from "@/lib/types";

const STATUS_LABELS: Record<string, string> = {
  interested: "Interested",
  preparing_documents: "Preparing documents",
  applied: "Applied",
  approved: "Approved",
  rejected: "Rejected",
};

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded border border-gray-200 bg-white p-4">
      <p className="text-3xl font-bold">{value}</p>
      <p className="text-sm text-gray-600">{label}</p>
    </div>
  );
}

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserOut | null>(null);
  const [data, setData] = useState<Dashboard | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login");
      return;
    }
    let cancelled = false;
    Promise.all([api<UserOut>("/auth/me"), api<Dashboard>("/dashboard")])
      .then(([me, stats]) => {
        if (cancelled) return;
        setUser(me);
        setData(stats);
      })
      .catch((err) => {
        if (cancelled) return;
        if (err instanceof ApiError && err.status === 401) {
          router.replace("/login");
          return;
        }
        setError(err instanceof Error ? err.message : "Something went wrong");
      });
    return () => {
      cancelled = true;
    };
  }, [router]);

  if (error) {
    return (
      <p className="rounded border border-red-300 bg-red-50 p-3 text-red-800">
        {error}
      </p>
    );
  }
  if (!data || !user) return <p className="text-gray-600">Loading...</p>;

  const profile = data.profile;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">Welcome, {user.full_name}</h1>
        <p className="text-sm text-gray-600">{user.email}</p>
        {user.role === "admin" && (
          <p className="mt-1 text-sm">
            Admin tools are available in the{" "}
            <a
              href={`${(process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001/api/v1").replace("/api/v1", "")}/docs`}
              target="_blank"
              rel="noreferrer"
              className="text-blue-700 underline"
            >
              API docs
            </a>
            .
          </p>
        )}
      </div>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <Stat label="Schemes in our database" value={data.total_active_schemes} />
        <Stat label="Saved schemes" value={data.saved_schemes_count} />
        <Stat label="Applications you track" value={data.applications.total} />
      </section>

      <section className="space-y-3">
        <h2 className="text-lg font-semibold">Your application tracker</h2>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
          {Object.entries(data.applications.by_status).map(([status, count]) => (
            <div
              key={status}
              className="rounded border border-gray-200 bg-white p-3"
            >
              <p className="text-xl font-semibold">{count}</p>
              <p className="text-xs text-gray-600">
                {STATUS_LABELS[status] ?? status.replace(/_/g, " ")}
              </p>
            </div>
          ))}
        </div>
      </section>

      <section className="space-y-3 rounded border border-gray-200 bg-white p-4">
        <h2 className="text-lg font-semibold">Your profile</h2>
        {profile.exists ? (
          <>
            <p className="text-sm text-gray-700">
              {profile.filled_fields} of {profile.total_fields} fields filled (
              {profile.completeness_percent}%). A fuller profile gives more
              useful scheme matches.
            </p>
            <div className="h-2 w-full rounded bg-gray-200">
              <div
                className="h-2 rounded bg-blue-600"
                style={{ width: `${profile.completeness_percent}%` }}
              />
            </div>
            {profile.missing_fields.length > 0 && (
              <p className="text-sm text-gray-600">
                Still empty:{" "}
                {profile.missing_fields
                  .map((field) => field.replace(/_/g, " "))
                  .join(", ")}
              </p>
            )}
          </>
        ) : (
          <p className="text-sm text-gray-700">
            You have not created a profile yet. It is optional, and you can
            delete it at any time.{" "}
            <Link href="/profile" className="text-blue-700 underline">
              Create profile
            </Link>
          </p>
        )}
      </section>

      <p className="text-xs text-gray-500">{data.note}</p>
    </div>
  );
}
