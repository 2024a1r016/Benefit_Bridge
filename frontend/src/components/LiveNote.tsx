"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { SchemePage } from "@/lib/types";

// The note always states the real counts from the API.
export default function LiveNote() {
  const [counts, setCounts] = useState<{ total: number; verified: number } | null>(null);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      api<SchemePage>("/schemes?page_size=1", { auth: false }),
      api<SchemePage>("/schemes?verification_status=verified&page_size=1", { auth: false }),
    ])
      .then(([all, verified]) => {
        if (!cancelled) setCounts({ total: all.total, verified: verified.total });
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <section className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
      <p>
        <strong>Please note:</strong> this app is informational only. It does
        not make official eligibility decisions and it never applies to
        anything on your behalf.{" "}
        {counts ? (
          <>
            Our database holds {counts.total} schemes. {counts.verified} of
            them {counts.verified === 1 ? "has" : "have"} been checked against
            the official source; the other {counts.total - counts.verified} are
            marked &quot;not yet verified&quot;.
          </>
        ) : (
          <>Each scheme shows whether it has been checked against the official source.</>
        )}{" "}
        Always confirm details on the official website.
      </p>
    </section>
  );
}
