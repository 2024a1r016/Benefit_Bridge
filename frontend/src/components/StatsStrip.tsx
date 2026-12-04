"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { SchemePage } from "@/lib/types";

function CountUp({ to }: { to: number }) {
  const [value, setValue] = useState(0);

  useEffect(() => {
    if (to <= 0) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setValue(to);
      return;
    }
    const start = performance.now();
    const duration = 900;
    let frame = 0;
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      setValue(Math.round(to * (1 - Math.pow(1 - t, 3))));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [to]);

  return <>{value}</>;
}

type Stats = { schemes: number; verified: number; categories: number };

// All three numbers come from the live API, so they stay true as the data
// changes. Nothing here is hardcoded.
export default function StatsStrip() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      api<SchemePage>("/schemes?page_size=50", { auth: false }),
      api<SchemePage>("/schemes?verification_status=verified&page_size=1", { auth: false }),
    ])
      .then(([all, verified]) => {
        if (cancelled) return;
        setStats({
          schemes: all.total,
          verified: verified.total,
          categories: new Set(all.items.map((s) => s.category)).size,
        });
      })
      .catch(() => {
        if (!cancelled) setFailed(true);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  if (failed) return null;

  const items = [
    { value: stats?.schemes ?? 0, label: "Schemes to explore", tone: "text-orange-800" },
    { value: stats?.verified ?? 0, label: "Checked against official sources", tone: "text-green-700" },
    { value: stats?.categories ?? 0, label: "Categories covered", tone: "text-orange-800" },
  ];

  return (
    <section className="grid grid-cols-3 gap-3">
      {items.map((item) =>
        stats ? (
          <div
            key={item.label}
            className="rounded-2xl border border-orange-100 bg-white p-4 text-center shadow-sm"
          >
            <p className={`font-serif text-3xl font-bold ${item.tone}`}>
              <CountUp to={item.value} />
            </p>
            <p className="mt-1 text-xs text-gray-600 sm:text-sm">{item.label}</p>
          </div>
        ) : (
          <div key={item.label} className="skeleton h-24" />
        )
      )}
    </section>
  );
}
