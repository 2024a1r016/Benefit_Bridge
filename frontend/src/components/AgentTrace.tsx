"use client";

import { useEffect, useState } from "react";

// Shows what the agent did, one step at a time for the newest answer. The
// steps come from the server, so this list is a record, not an animation.
export default function AgentTrace({
  steps,
  animate = false,
}: {
  steps: string[];
  animate?: boolean;
}) {
  const [shown, setShown] = useState(animate ? 0 : steps.length);

  useEffect(() => {
    if (
      !animate ||
      steps.length === 0 ||
      window.matchMedia("(prefers-reduced-motion: reduce)").matches
    ) {
      setShown(steps.length);
      return;
    }
    setShown(0);
    let count = 0;
    const timer = window.setInterval(() => {
      count += 1;
      setShown(count);
      if (count >= steps.length) window.clearInterval(timer);
    }, 450);
    return () => window.clearInterval(timer);
  }, [animate, steps]);

  if (steps.length === 0) return null;

  return (
    <details
      open={animate}
      className="mt-3 rounded-xl border border-green-200 bg-green-50/60 p-3 text-sm"
    >
      <summary className="cursor-pointer font-semibold text-green-900">
        How the agent worked ({steps.length} steps)
      </summary>
      <ol className="mt-2 space-y-1.5">
        {steps.slice(0, shown).map((step, i) => (
          <li key={i} className="flex gap-2 text-green-950">
            <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-green-600 text-xs font-bold text-white">
              {i + 1}
            </span>
            <span>{step}</span>
          </li>
        ))}
      </ol>
    </details>
  );
}
