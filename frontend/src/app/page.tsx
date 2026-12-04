import Link from "next/link";
import HeroCarousel from "@/components/HeroCarousel";
import Icon from "@/components/Icon";
import Illustration, { type ArtName } from "@/components/Illustration";
import LiveNote from "@/components/LiveNote";
import QuickFinder from "@/components/QuickFinder";
import Reveal from "@/components/Reveal";
import StatsStrip from "@/components/StatsStrip";

const GROUPS: { art: ArtName; title: string; text: string }[] = [
  { art: "student", title: "Students", text: "Scholarships and education support." },
  { art: "farmer", title: "Farmers", text: "Income support for farming families." },
  { art: "senior", title: "Senior citizens", text: "Pensions and care in later life." },
  { art: "entrepreneur", title: "Small business", text: "Loans for small businesses." },
  { art: "family", title: "Families", text: "Health cover and housing support." },
];

const STEPS = [
  {
    icon: "user",
    title: "Tell us a little",
    text: "Add an optional profile. Every field is voluntary and you can delete it any time.",
  },
  {
    icon: "search",
    title: "Search in plain words",
    text: "Type what you need, like \"help for unemployed young people\". Search matches meaning, not just keywords.",
  },
  {
    icon: "shield",
    title: "See why it fits",
    text: "Each scheme shows which criteria are met, which are not and what is missing, with official links.",
  },
];

const CHIPS = ["Optional profile", "Plain-language search", "Official links"];

export default function Home() {
  return (
    <div className="space-y-14">
      <section className="overflow-hidden rounded-3xl border border-orange-200 bg-gradient-to-br from-orange-100 via-amber-50 to-green-50 p-6 shadow-sm sm:p-10">
        <div className="grid items-center gap-10 md:grid-cols-2">
          <div>
            <p className="inline-block rounded-full bg-white/80 px-3 py-1 text-xs font-medium text-orange-800 shadow-sm">
              Made for citizens of India
            </p>
            <h1 className="mt-4 text-3xl font-bold leading-tight text-gray-900 sm:text-4xl">
              Find government schemes that{" "}
              <span className="text-orange-700">may fit you</span>
            </h1>
            <p className="mt-4 text-gray-700">
              Government benefits are spread across many portals. Citizen
              Benefit Navigator brings them together and explains, in plain
              language, why a scheme may or may not suit you.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <Link
                href="/register"
                className="btn-press rounded-xl bg-orange-700 px-5 py-2.5 font-semibold text-white shadow-md hover:bg-orange-800"
              >
                Get started
              </Link>
              <Link
                href="/schemes"
                className="btn-press rounded-xl border border-orange-300 bg-white px-5 py-2.5 font-semibold text-orange-800 hover:bg-orange-50"
              >
                Browse schemes
              </Link>
            </div>
            <ul className="mt-6 flex flex-wrap gap-2">
              {CHIPS.map((chip) => (
                <li
                  key={chip}
                  className="rounded-full border border-green-200 bg-white/80 px-3 py-1 text-xs font-medium text-green-800"
                >
                  {chip}
                </li>
              ))}
            </ul>
          </div>

          <HeroCarousel />
        </div>
      </section>

      <StatsStrip />

      <QuickFinder />

      <section>
        <Reveal>
          <h2 className="text-2xl font-bold">Who it helps</h2>
          <p className="mt-1 text-gray-600">
            Schemes for every stage of life, in one place.
          </p>
        </Reveal>
        <div className="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {GROUPS.map((g, index) => (
            <Reveal key={g.title} delay={index * 90} className="h-full">
              <Link
                href="/schemes"
                className="group block h-full overflow-hidden rounded-2xl border border-orange-100 bg-white shadow-sm transition hover:-translate-y-1 hover:shadow-lg"
              >
                <div className="overflow-hidden">
                  <Illustration
                    name={g.art}
                    className="aspect-[4/3] w-full transition duration-500 group-hover:scale-105"
                  />
                </div>
                <div className="p-4">
                  <p className="font-semibold text-gray-900">{g.title}</p>
                  <p className="text-sm text-gray-600">{g.text}</p>
                </div>
              </Link>
            </Reveal>
          ))}
          <Reveal delay={GROUPS.length * 90} className="h-full">
            <Link
              href="/schemes"
              className="flex h-full min-h-48 flex-col items-center justify-center rounded-2xl border-2 border-dashed border-orange-300 bg-orange-50 p-6 text-center transition hover:bg-orange-100"
            >
              <span className="flex h-12 w-12 items-center justify-center rounded-full bg-orange-700 text-white">
                <Icon name="search" />
              </span>
              <span className="mt-3 font-semibold text-orange-900">
                Browse all schemes
              </span>
              <span className="mt-1 text-sm text-gray-600">
                Search in plain words
              </span>
            </Link>
          </Reveal>
        </div>
      </section>

      <section>
        <Reveal>
          <h2 className="text-2xl font-bold">How it works</h2>
        </Reveal>
        <div className="mt-5 grid gap-4 sm:grid-cols-3">
          {STEPS.map((s, index) => (
            <Reveal key={s.title} delay={index * 120} className="h-full">
              <div className="h-full rounded-2xl border border-orange-100 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md">
                <div className="flex items-center gap-3">
                  <span className="flex h-11 w-11 items-center justify-center rounded-full bg-orange-100 text-orange-800">
                    <Icon name={s.icon} />
                  </span>
                  <span className="text-sm font-semibold text-green-700">
                    Step {index + 1}
                  </span>
                </div>
                <h3 className="mt-3 font-semibold">{s.title}</h3>
                <p className="mt-1 text-sm text-gray-600">{s.text}</p>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      <Reveal>
        <LiveNote />
      </Reveal>
    </div>
  );
}
