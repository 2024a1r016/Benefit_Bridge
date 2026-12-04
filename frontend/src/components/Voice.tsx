"use client";

import { useEffect, useRef, useState } from "react";

export const VOICE_LANGS: { code: string; label: string }[] = [
  { code: "en-IN", label: "English" },
  { code: "hi-IN", label: "हिन्दी (Hindi)" },
  { code: "ur-PK", label: "اردو (Urdu)" },
];

type RecResult = { transcript: string };
type RecEvent = { results: ArrayLike<ArrayLike<RecResult>> };
type Recognition = {
  lang: string;
  interimResults: boolean;
  maxAlternatives: number;
  continuous: boolean;
  onresult: ((e: RecEvent) => void) | null;
  onerror: ((e: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
};
type RecognitionCtor = new () => Recognition;

function getRecognitionCtor(): RecognitionCtor | null {
  const w = window as unknown as {
    SpeechRecognition?: RecognitionCtor;
    webkitSpeechRecognition?: RecognitionCtor;
  };
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

function MicIcon({ className = "h-5 w-5" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"
      strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden="true">
      <rect x="9" y="3" width="6" height="11" rx="3" />
      <path d="M5 11a7 7 0 0 0 14 0M12 18v3" />
    </svg>
  );
}

function SpeakerIcon({ className = "h-4 w-4" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"
      strokeLinecap="round" strokeLinejoin="round" className={className} aria-hidden="true">
      <path d="M4 9v6h4l5 4V5L8 9H4z" />
      <path d="M16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11" />
    </svg>
  );
}

// Microphone button plus a language picker. Calls onText with what was heard.
export function VoiceInput({
  onText,
  onLangChange,
}: {
  onText: (text: string) => void;
  onLangChange?: (lang: string) => void;
}) {
  const [supported, setSupported] = useState(true);
  const [lang, setLang] = useState("en-IN");
  const [listening, setListening] = useState(false);
  const [message, setMessage] = useState("");
  const recRef = useRef<Recognition | null>(null);

  useEffect(() => {
    setSupported(getRecognitionCtor() !== null);
    return () => recRef.current?.stop();
  }, []);

  function changeLang(code: string) {
    setLang(code);
    onLangChange?.(code);
  }

  function toggle() {
    setMessage("");
    if (listening) {
      recRef.current?.stop();
      return;
    }
    const Ctor = getRecognitionCtor();
    if (!Ctor) return;
    const rec = new Ctor();
    rec.lang = lang;
    rec.interimResults = false;
    rec.continuous = false;
    rec.maxAlternatives = 1;
    rec.onresult = (e) => {
      const text = e.results[0]?.[0]?.transcript?.trim();
      if (text) onText(text);
      else setMessage("I could not hear anything. Please try again.");
    };
    rec.onerror = (e) => {
      if (e.error === "not-allowed" || e.error === "service-not-allowed")
        setMessage("Microphone permission was blocked. Allow it in the browser address bar.");
      else if (e.error === "no-speech")
        setMessage("I could not hear anything. Please try again.");
      else if (e.error === "language-not-supported")
        setMessage("This browser cannot recognise that language.");
      else if (e.error === "network")
        setMessage("Voice recognition needs an internet connection.");
      else setMessage("Voice input did not work. You can type instead.");
    };
    rec.onend = () => setListening(false);
    recRef.current = rec;
    try {
      rec.start();
      setListening(true);
    } catch {
      setMessage("Voice input could not start. Please try again.");
    }
  }

  if (!supported)
    return (
      <p className="text-xs text-gray-500">
        Voice input needs Google Chrome or Microsoft Edge. You can type instead.
      </p>
    );

  return (
    <div className="flex flex-wrap items-center gap-2">
      <button
        type="button"
        onClick={toggle}
        aria-pressed={listening}
        aria-label={listening ? "Stop listening" : "Speak your question"}
        className={`btn-press flex items-center gap-2 rounded-xl border px-3 py-2 text-sm font-medium ${
          listening
            ? "border-red-300 bg-red-50 text-red-700"
            : "border-orange-300 bg-white text-orange-800 hover:bg-orange-50"
        }`}
      >
        <MicIcon />
        {listening ? "Listening... tap to stop" : "Speak"}
      </button>
      <select
        aria-label="Voice language"
        value={lang}
        onChange={(e) => changeLang(e.target.value)}
        className="rounded-xl border border-orange-200 bg-white px-2 py-2 text-sm"
      >
        {VOICE_LANGS.map((l) => (
          <option key={l.code} value={l.code}>
            {l.label}
          </option>
        ))}
      </select>
      {message && <span className="text-xs text-red-700">{message}</span>}
    </div>
  );
}

// Reads the given text aloud using a voice installed on the computer.
export function SpeakButton({ text, lang = "en-IN" }: { text: string; lang?: string }) {
  const [speaking, setSpeaking] = useState(false);
  const [message, setMessage] = useState("");

  useEffect(() => {
    return () => {
      if (typeof window !== "undefined" && "speechSynthesis" in window)
        window.speechSynthesis.cancel();
    };
  }, []);

  function toggle() {
    setMessage("");
    if (!("speechSynthesis" in window)) {
      setMessage("Reading aloud is not available in this browser.");
      return;
    }
    const synth = window.speechSynthesis;
    if (speaking) {
      synth.cancel();
      setSpeaking(false);
      return;
    }
    const prefix = lang.split("-")[0];
    const hasVoice = synth.getVoices().some((v) => v.lang.toLowerCase().startsWith(prefix));
    if (!hasVoice && synth.getVoices().length > 0)
      setMessage("No voice for this language is installed on this computer, so it may sound wrong.");
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang;
    u.onend = () => setSpeaking(false);
    u.onerror = () => setSpeaking(false);
    synth.cancel();
    synth.speak(u);
    setSpeaking(true);
  }

  return (
    <span className="inline-flex flex-wrap items-center gap-2">
      <button
        type="button"
        onClick={toggle}
        aria-label={speaking ? "Stop reading aloud" : "Read this aloud"}
        className="btn-press inline-flex items-center gap-1 rounded-lg border border-orange-200 bg-white px-2 py-1 text-xs font-medium text-orange-800 hover:bg-orange-50"
      >
        <SpeakerIcon />
        {speaking ? "Stop" : "Listen"}
      </button>
      {message && <span className="text-xs text-amber-800">{message}</span>}
    </span>
  );
}
