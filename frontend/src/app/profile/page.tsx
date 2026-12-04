"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, ApiError } from "@/lib/api";
import { getToken } from "@/lib/auth";

type Profile = {
  date_of_birth: string | null;
  gender: string | null;
  state: string | null;
  district: string | null;
  income_range: string | null;
  education_level: string | null;
  occupation_status: string | null;
  is_student: boolean | null;
  household_size: number | null;
  social_category: string | null;
  has_disability: boolean | null;
  household_circumstances: string[];
  interests: string[];
};

type Form = {
  date_of_birth: string;
  gender: string;
  state: string;
  district: string;
  income_range: string;
  education_level: string;
  occupation_status: string;
  is_student: string;
  household_size: string;
  social_category: string;
  has_disability: string;
  household_circumstances: string[];
  interests: string[];
};

const GENDER = ["female", "male", "other", "prefer_not_to_say"];
const INCOME: [string, string][] = [
  ["below_1_lakh", "Below Rs 1 lakh"],
  ["1_to_2_5_lakh", "Rs 1 to 2.5 lakh"],
  ["2_5_to_5_lakh", "Rs 2.5 to 5 lakh"],
  ["5_to_8_lakh", "Rs 5 to 8 lakh"],
  ["above_8_lakh", "Above Rs 8 lakh"],
];
const EDUCATION = [
  "none", "below_10th", "10th_pass", "12th_pass", "diploma",
  "undergraduate", "postgraduate", "doctorate",
];
const OCCUPATION = [
  "student", "unemployed", "farmer", "salaried", "self_employed",
  "daily_wage_worker", "homemaker", "retired", "other",
];
const SOCIAL = ["general", "obc", "sc", "st", "ews", "prefer_not_to_say"];
const CIRCUMSTANCES = [
  "single_parent", "widow", "orphan", "below_poverty_line",
  "rural_household", "migrant_worker", "caregiver_of_elderly",
];
const INTERESTS = [
  "education", "employment", "healthcare", "housing", "agriculture",
  "senior_citizens", "entrepreneurship", "women_child", "financial",
];

const nice = (v: string) => v.replace(/_/g, " ");

const emptyForm: Form = {
  date_of_birth: "",
  gender: "",
  state: "",
  district: "",
  income_range: "",
  education_level: "",
  occupation_status: "",
  is_student: "",
  household_size: "",
  social_category: "",
  has_disability: "",
  household_circumstances: [],
  interests: [],
};

function triToText(v: boolean | null): string {
  return v === true ? "yes" : v === false ? "no" : "";
}
function textToTri(v: string): boolean | null {
  return v === "yes" ? true : v === "no" ? false : null;
}
function orNull(v: string): string | null {
  const t = v.trim();
  return t === "" ? null : t;
}

function fromProfile(p: Profile): Form {
  return {
    date_of_birth: p.date_of_birth ?? "",
    gender: p.gender ?? "",
    state: p.state ?? "",
    district: p.district ?? "",
    income_range: p.income_range ?? "",
    education_level: p.education_level ?? "",
    occupation_status: p.occupation_status ?? "",
    is_student: triToText(p.is_student),
    household_size: p.household_size === null ? "" : String(p.household_size),
    social_category: p.social_category ?? "",
    has_disability: triToText(p.has_disability),
    household_circumstances: p.household_circumstances ?? [],
    interests: p.interests ?? [],
  };
}

// Blank fields are sent as null, which means "not provided", never "no".
function toPayload(f: Form) {
  return {
    date_of_birth: orNull(f.date_of_birth),
    gender: orNull(f.gender),
    state: orNull(f.state),
    district: orNull(f.district),
    income_range: orNull(f.income_range),
    education_level: orNull(f.education_level),
    occupation_status: orNull(f.occupation_status),
    is_student: textToTri(f.is_student),
    household_size: f.household_size.trim() === "" ? null : Number(f.household_size),
    social_category: orNull(f.social_category),
    has_disability: textToTri(f.has_disability),
    household_circumstances: f.household_circumstances,
    interests: f.interests,
  };
}

export default function ProfilePage() {
  const [form, setForm] = useState<Form>(emptyForm);
  const [exists, setExists] = useState(false);
  const [loading, setLoading] = useState(true);
  const [loggedIn, setLoggedIn] = useState(true);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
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
        const p = await api<Profile>("/profile");
        if (cancelled) return;
        setForm(fromProfile(p));
        setExists(true);
      } catch (e) {
        if (cancelled) return;
        if (e instanceof ApiError && e.status === 404) {
          setExists(false); // no profile yet: show the empty form
        } else if (e instanceof ApiError && e.status === 401) {
          setLoggedIn(false);
        } else {
          setError(e instanceof Error ? e.message : "Could not load profile.");
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, []);

  function setField<K extends keyof Form>(key: K, value: Form[K]) {
    setForm((f) => ({ ...f, [key]: value }));
    setMessage("");
  }

  function toggle(key: "household_circumstances" | "interests", value: string) {
    setForm((f) => {
      const list = f[key];
      return {
        ...f,
        [key]: list.includes(value)
          ? list.filter((x) => x !== value)
          : [...list, value],
      };
    });
    setMessage("");
  }

  async function save(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");
    try {
      const payload = toPayload(form);
      // POST creates the profile; PATCH updates it. Nulls clear optional fields.
      const saved = await api<Profile>("/profile", {
        method: exists ? "PATCH" : "POST",
        body: payload,
      });
      setForm(fromProfile(saved));
      setExists(true);
      setMessage("Profile saved.");
    } catch (err) {
      if (err instanceof ApiError && err.status === 401)
        setError("Your session expired. Please log in again.");
      else setError(err instanceof Error ? err.message : "Could not save.");
    } finally {
      setBusy(false);
    }
  }

  async function remove() {
    if (!window.confirm("Delete your profile? This cannot be undone.")) return;
    setBusy(true);
    setError("");
    setMessage("");
    try {
      await api("/profile", { method: "DELETE" });
      setForm(emptyForm);
      setExists(false);
      setMessage("Profile deleted.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete.");
    } finally {
      setBusy(false);
    }
  }

  const input = "mt-1 w-full rounded border border-gray-300 p-2";
  const label = "block text-sm font-medium";

  if (loading) return <p className="p-6 text-gray-600">Loading...</p>;

  if (!loggedIn)
    return (
      <div className="mx-auto max-w-2xl p-6">
        <p>
          Please{" "}
          <Link href="/login" className="text-blue-700 underline">
            log in
          </Link>{" "}
          to manage your profile.
        </p>
      </div>
    );

  return (
    <div className="mx-auto max-w-2xl p-6">
      <h1 className="text-2xl font-bold">Your profile</h1>
      <div className="mt-3 rounded border border-blue-200 bg-blue-50 p-3 text-sm text-blue-900">
        Everything here is optional. Share only what you are comfortable with.
        We use it only to check scheme criteria. A blank field means &quot;not
        provided&quot; and is never treated as &quot;no&quot;. You can edit or
        delete your profile at any time.
      </div>

      <form onSubmit={save} className="mt-4 space-y-4">
        <div>
          <label className={label}>Date of birth (used to work out age)</label>
          <input
            type="date"
            className={input}
            value={form.date_of_birth}
            onChange={(e) => setField("date_of_birth", e.target.value)}
          />
        </div>

        <div>
          <label className={label}>State (some schemes apply only in certain states)</label>
          <input
            className={input}
            maxLength={80}
            value={form.state}
            onChange={(e) => setField("state", e.target.value)}
            placeholder="e.g. Jammu and Kashmir"
          />
        </div>

        <div>
          <label className={label}>District</label>
          <input
            className={input}
            maxLength={80}
            value={form.district}
            onChange={(e) => setField("district", e.target.value)}
          />
        </div>

        <div>
          <label className={label}>Annual household income (many schemes have income limits)</label>
          <select
            className={input}
            value={form.income_range}
            onChange={(e) => setField("income_range", e.target.value)}
          >
            <option value="">Not provided</option>
            {INCOME.map(([v, t]) => (
              <option key={v} value={v}>
                {t}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>Education level</label>
          <select
            className={input}
            value={form.education_level}
            onChange={(e) => setField("education_level", e.target.value)}
          >
            <option value="">Not provided</option>
            {EDUCATION.map((v) => (
              <option key={v} value={v}>
                {nice(v)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>Occupation or employment status</label>
          <select
            className={input}
            value={form.occupation_status}
            onChange={(e) => setField("occupation_status", e.target.value)}
          >
            <option value="">Not provided</option>
            {OCCUPATION.map((v) => (
              <option key={v} value={v}>
                {nice(v)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>Are you currently a student?</label>
          <select
            className={input}
            value={form.is_student}
            onChange={(e) => setField("is_student", e.target.value)}
          >
            <option value="">Not provided</option>
            <option value="yes">Yes</option>
            <option value="no">No</option>
          </select>
        </div>

        <div>
          <label className={label}>Household size</label>
          <input
            type="number"
            min={1}
            max={50}
            className={input}
            value={form.household_size}
            onChange={(e) => setField("household_size", e.target.value)}
          />
        </div>

        <div>
          <label className={label}>Gender (optional)</label>
          <select
            className={input}
            value={form.gender}
            onChange={(e) => setField("gender", e.target.value)}
          >
            <option value="">Not provided</option>
            {GENDER.map((v) => (
              <option key={v} value={v}>
                {nice(v)}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>Social category (optional, sensitive: only if a scheme asks)</label>
          <select
            className={input}
            value={form.social_category}
            onChange={(e) => setField("social_category", e.target.value)}
          >
            <option value="">Not provided</option>
            {SOCIAL.map((v) => (
              <option key={v} value={v}>
                {v === "prefer_not_to_say" ? "prefer not to say" : v.toUpperCase()}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className={label}>Disability status (optional, sensitive: only if a scheme asks)</label>
          <select
            className={input}
            value={form.has_disability}
            onChange={(e) => setField("has_disability", e.target.value)}
          >
            <option value="">Not provided</option>
            <option value="yes">Yes</option>
            <option value="no">No</option>
          </select>
        </div>

        <fieldset>
          <legend className={label}>Household circumstances (optional)</legend>
          <div className="mt-1 grid grid-cols-1 gap-1 sm:grid-cols-2">
            {CIRCUMSTANCES.map((v) => (
              <label key={v} className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  checked={form.household_circumstances.includes(v)}
                  onChange={() => toggle("household_circumstances", v)}
                />
                {nice(v)}
              </label>
            ))}
          </div>
        </fieldset>

        <fieldset>
          <legend className={label}>Areas of interest (used to rank results)</legend>
          <div className="mt-1 grid grid-cols-1 gap-1 sm:grid-cols-2">
            {INTERESTS.map((v) => (
              <label key={v} className="flex items-center gap-2 text-sm">
                <input
                  type="checkbox"
                  checked={form.interests.includes(v)}
                  onChange={() => toggle("interests", v)}
                />
                {nice(v)}
              </label>
            ))}
          </div>
        </fieldset>

        {error && <p className="text-sm text-red-700">{error}</p>}
        {message && <p className="text-sm text-green-700">{message}</p>}

        <div className="flex gap-3">
          <button
            type="submit"
            disabled={busy}
            className="rounded bg-blue-700 px-4 py-2 text-white disabled:opacity-60"
          >
            {busy ? "Please wait..." : exists ? "Save changes" : "Create profile"}
          </button>
          {exists && (
            <button
              type="button"
              onClick={remove}
              disabled={busy}
              className="rounded border border-red-300 px-4 py-2 text-red-700 disabled:opacity-60"
            >
              Delete profile
            </button>
          )}
        </div>
      </form>
    </div>
  );
}
