"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { setToken } from "@/lib/auth";
import type { TokenOut } from "@/lib/types";

const CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID ?? "";

type GoogleId = {
  initialize: (config: {
    client_id: string;
    callback: (response: { credential: string }) => void;
  }) => void;
  renderButton: (element: HTMLElement, options: Record<string, unknown>) => void;
};

declare global {
  interface Window {
    google?: { accounts: { id: GoogleId } };
  }
}

export default function GoogleButton() {
  const router = useRouter();
  const box = useRef<HTMLDivElement>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!CLIENT_ID) return;

    function setup() {
      const google = window.google?.accounts.id;
      if (!google || !box.current) return;
      google.initialize({
        client_id: CLIENT_ID,
        callback: async (response) => {
          setError(null);
          try {
            const data = await api<TokenOut>("/auth/google", {
              method: "POST",
              body: { credential: response.credential },
              auth: false,
            });
            setToken(data.access_token);
            router.push("/dashboard");
          } catch (err) {
            setError(err instanceof Error ? err.message : "Google sign-in failed");
          }
        },
      });
      google.renderButton(box.current, {
        theme: "outline",
        size: "large",
        text: "continue_with",
        shape: "pill",
        width: Math.min(box.current.offsetWidth || 320, 400),
      });
    }

    if (window.google) {
      setup();
      return;
    }
    const existing = document.getElementById("google-gsi");
    if (existing) {
      existing.addEventListener("load", setup);
      return;
    }
    const script = document.createElement("script");
    script.id = "google-gsi";
    script.src = "https://accounts.google.com/gsi/client";
    script.async = true;
    script.defer = true;
    script.onload = setup;
    document.head.appendChild(script);
  }, [router]);

  if (!CLIENT_ID) return null;

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-3 text-xs text-gray-500">
        <span className="h-px flex-1 bg-orange-100" />
        or
        <span className="h-px flex-1 bg-orange-100" />
      </div>
      <div ref={box} className="flex min-h-[44px] justify-center" />
      {error && (
        <p className="rounded-lg border border-red-300 bg-red-50 p-2 text-sm text-red-800">
          {error}
        </p>
      )}
    </div>
  );
}
