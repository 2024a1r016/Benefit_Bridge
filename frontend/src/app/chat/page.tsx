"use client";

import Link from "next/link";
import { type FormEvent, useEffect, useRef, useState } from "react";
import AgentAvatar from "@/components/AgentAvatar";
import AgentTrace from "@/components/AgentTrace";
import IllustrationMore from "@/components/IllustrationMore";
import VerificationBadge from "@/components/VerificationBadge";
import { SpeakButton, VoiceInput } from "@/components/Voice";
import { ApiError, api } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { AGENT_NAME, AGENT_TAG } from "@/lib/brand";

type Source = {
  name: string;
  official_url: string | null;
  verification_status: string;
  similarity: number;
  eligibility_status?: string | null;
  eligibility_summary?: string | null;
};

type ChatReply = {
  found: boolean;
  answer_mode: string;
  answer: string;
  sources: Source[];
  disclaimer: string;
  agent_steps?: string[];
};

type Turn =
  | { role: "user"; text: string }
  | { role: "bot"; reply: ChatReply }
  | { role: "error"; text: string };

const EXAMPLES = [
  "Which scholarships might suit me?",
  "What documents are needed for PM-KISAN?",
  "Where can I apply for a pension scheme?",
  "किसानों के लिए कौन सी योजना है?",
  "बुजुर्गों के लिए पेंशन",
];

const ELIGIBILITY: Record<string, { label: string; cls: string }> = {
  appears_eligible: {
    label: "Appears eligible",
    cls: "border-green-300 bg-green-100 text-green-800",
  },
  needs_more_info: {
    label: "Needs more information",
    cls: "border-amber-300 bg-amber-100 text-amber-900",
  },
  likely_ineligible: {
    label: "Likely not eligible",
    cls: "border-red-300 bg-red-100 text-red-800",
  },
  cannot_determine: {
    label: "Cannot be determined",
    cls: "border-gray-300 bg-gray-100 text-gray-700",
  },
};

// Text for the Listen button: the readable lines only. Web addresses are left
// out because a voice reading a URL aloud is not useful.
function spokenText(reply: ChatReply): string {
  const lines = reply.answer
    .split("\n")
    .map((line) => line.trim())
    .filter((line) => line && !/https?:\/\//i.test(line));
  return lines.join(". ").slice(0, 1200);
}

function BotMessage({ reply, latest }: { reply: ChatReply; latest: boolean }) {
  return (
    <div className="flex gap-3">
      <div className="mt-1">
        <AgentAvatar size="sm" />
      </div>
      <div className="min-w-0 flex-1 rounded-2xl rounded-tl-sm border border-orange-100 bg-white p-4 shadow-sm">
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-gray-800">
          {reply.answer}
        </p>

        {!reply.found && (
          <p className="mt-2 rounded-lg bg-amber-50 p-2 text-xs text-amber-900">
            Nothing in our scheme records matched this question closely enough.
            Try different words, or browse the{" "}
            <Link href="/schemes" className="font-medium underline">
              scheme list
            </Link>
            .
          </p>
        )}

        {reply.sources.length > 0 && (
          <div className="mt-4 border-t border-orange-100 pt-3">
            <p className="text-sm font-semibold text-orange-900">
              Sources (from our scheme records)
            </p>
            <ul className="mt-2 space-y-2">
              {reply.sources.map((s, i) => {
                const elig = s.eligibility_status
                  ? ELIGIBILITY[s.eligibility_status]
                  : undefined;
                return (
                  <li
                    key={i}
                    className="rounded-xl bg-orange-50/60 px-3 py-2 text-sm"
                  >
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-medium">{s.name}</span>
                      <VerificationBadge status={s.verification_status} />
                      {s.official_url && (
                        <a
                          href={s.official_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="font-medium text-orange-800 underline"
                        >
                          Official site
                        </a>
                      )}
                      <span className="text-xs text-gray-500">
                        match {s.similarity.toFixed(2)} (closeness of meaning,
                        not eligibility)
                      </span>
                    </div>
                    {elig && (
                      <div className="mt-2 flex flex-wrap items-center gap-2">
                        <span
                          className={`inline-block rounded border px-2 py-0.5 text-xs font-medium ${elig.cls}`}
                        >
                          {elig.label}
                        </span>
                        <span className="text-xs text-gray-600">
                          {s.eligibility_summary} Based on your saved profile,
                          not an official decision.
                        </span>
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
          </div>
        )}

        <AgentTrace steps={reply.agent_steps ?? []} animate={latest} />

        <div className="mt-3 flex flex-wrap items-center gap-3">
          <SpeakButton text={spokenText(reply)} lang="en-IN" />
          <span className="text-xs text-gray-500">
            Answers are in English because our scheme records are in English.
          </span>
        </div>

        <p className="mt-3 text-xs text-gray-500">
          {reply.answer_mode === "llm"
            ? "Answer written by an AI model from the records above."
            : "Answer built from the records above (no AI model used)."}{" "}
          {reply.disclaimer}
        </p>
      </div>
    </div>
  );
}

export default function ChatPage() {
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [loggedIn, setLoggedIn] = useState(true);
  const endRef = useRef<HTMLDivElement>(null);
  // The microphone button keeps the function it was given when it started
  // listening, so it calls send through this ref to always use the latest one.
  const sendRef = useRef<(text: string) => void>(() => {});

  useEffect(() => {
    if (!getToken()) setLoggedIn(false);
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [turns, busy]);

  async function send(text: string) {
    const message = text.trim();
    if (message.length < 2 || busy) return;
    setInput("");
    setBusy(true);
    setTurns((t) => [...t, { role: "user", text: message }]);
    try {
      const reply = await api<ChatReply>("/chat", {
        method: "POST",
        body: { message },
      });
      setTurns((t) => [...t, { role: "bot", reply }]);
    } catch (e) {
      let msg = e instanceof Error ? e.message : "Something went wrong.";
      if (e instanceof ApiError && e.status === 401) {
        setLoggedIn(false);
        msg = "Your session expired. Please log in again.";
      } else if (e instanceof ApiError && e.status === 429) {
        msg =
          "Too many questions in a short time. Please wait a minute and try again.";
      }
      setTurns((t) => [...t, { role: "error", text: msg }]);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    sendRef.current = send;
  });

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    send(input);
  }

  if (!loggedIn)
    return (
      <div className="mx-auto max-w-md rounded-3xl border border-orange-100 bg-white p-6 text-center shadow-sm">
        <IllustrationMore
          name="welcome"
          className="mx-auto aspect-[4/3] w-48 overflow-hidden rounded-2xl"
        />
        <p className="mt-4">
          Please{" "}
          <Link href="/login" className="font-medium text-orange-800 underline">
            log in
          </Link>{" "}
          to use the {AGENT_TAG}.
        </p>
      </div>
    );

  let lastBot = -1;
  turns.forEach((t, i) => {
    if (t.role === "bot") lastBot = i;
  });

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <section className="overflow-hidden rounded-3xl border border-orange-200 bg-gradient-to-br from-orange-100 via-amber-50 to-green-50 shadow-sm">
        <div className="grid items-center gap-4 p-5 sm:grid-cols-[1fr_200px] sm:p-6">
          <div>
            <div className="flex items-center gap-3">
              <AgentAvatar size="lg" busy={busy} />
              <div>
                <p className="inline-block rounded-full bg-white/80 px-2.5 py-0.5 text-xs font-semibold text-green-800 shadow-sm">
                  {AGENT_TAG}
                </p>
                <h1 className="text-2xl font-bold sm:text-3xl">{AGENT_NAME}</h1>
              </div>
            </div>
            <p className="mt-3 text-sm text-gray-700">
              I am an AI agent that uses two tools: a multilingual search of our
              scheme records, and a rule-based eligibility checker that reads
              your saved profile. Ask by typing or by speaking in English, Hindi
              or Urdu. I answer only from stored records, always list my
              sources, and show the steps I took. If I find nothing, I say so
              instead of guessing. I do not make official eligibility
              decisions.
            </p>
          </div>
          <IllustrationMore
            name="welcome"
            className="hidden aspect-[4/3] w-full overflow-hidden rounded-2xl shadow-md ring-4 ring-white sm:block"
          />
        </div>
      </section>

      {turns.length === 0 && (
        <div>
          <p className="text-sm font-medium text-gray-700">Try one of these:</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {EXAMPLES.map((ex) => (
              <button
                key={ex}
                type="button"
                onClick={() => send(ex)}
                disabled={busy}
                className="btn-press rounded-full border border-green-200 bg-green-50 px-3 py-1.5 text-sm text-green-900 hover:bg-green-100 disabled:opacity-60"
              >
                {ex}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="space-y-4">
        {turns.map((t, i) => {
          if (t.role === "user")
            return (
              <div key={i} className="flex justify-end">
                <div className="max-w-[85%] rounded-2xl rounded-tr-sm bg-orange-700 px-4 py-3 text-sm text-white shadow-sm">
                  {t.text}
                </div>
              </div>
            );
          if (t.role === "error")
            return (
              <p
                key={i}
                className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-800"
              >
                {t.text}
              </p>
            );
          return <BotMessage key={i} reply={t.reply} latest={i === lastBot} />;
        })}
        {busy && (
          <div className="flex items-center gap-3" aria-live="polite">
            <AgentAvatar size="sm" busy />
            <div className="skeleton h-16 w-3/4" />
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="sticky bottom-3 space-y-3 rounded-2xl border border-orange-200 bg-white/95 p-3 shadow-lg backdrop-blur">
        <form onSubmit={onSubmit} className="flex gap-2">
          <input
            className="w-full rounded-xl border border-orange-200 bg-white px-3 py-2.5 shadow-sm focus:border-orange-600 focus:outline-none focus:ring-2 focus:ring-orange-200"
            value={input}
            maxLength={500}
            onChange={(e) => setInput(e.target.value)}
            placeholder={`Ask ${AGENT_NAME} about a scheme...`}
            aria-label="Your question"
          />
          <button
            type="submit"
            disabled={busy || input.trim().length < 2}
            className="btn-press rounded-xl bg-orange-700 px-5 py-2.5 font-medium text-white shadow-sm hover:bg-orange-800 disabled:opacity-60"
          >
            Ask
          </button>
        </form>
        <VoiceInput onText={(text) => sendRef.current(text)} />
        <p className="text-xs text-gray-500">
          A spoken question is sent straight away and appears above, so you can
          check what was heard. Voice input works in Chrome or Edge with an
          internet connection.
        </p>
      </div>
    </div>
  );
}
