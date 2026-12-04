"use client";

import { useEffect, useState } from "react";
import Illustration, { type ArtName } from "@/components/Illustration";

const SLIDES: { name: ArtName; caption: string }[] = [
  { name: "work", caption: "Jobs and skills for young people" },
  { name: "student", caption: "Scholarships for students" },
  { name: "farmer", caption: "Support for farming families" },
  { name: "senior", caption: "Pensions for senior citizens" },
  { name: "entrepreneur", caption: "Loans for small businesses" },
  { name: "family", caption: "Health cover and housing for families" },
];

export default function HeroCarousel() {
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    if (paused) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const timer = window.setInterval(() => {
      setIndex((current) => (current + 1) % SLIDES.length);
    }, 4000);
    return () => window.clearInterval(timer);
  }, [paused]);

  return (
    <div
      className="mx-auto w-full max-w-md"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
    >
      <div className="float-slow relative">
        <div className="relative aspect-[4/3] w-full overflow-hidden rounded-3xl shadow-xl ring-4 ring-white">
          {SLIDES.map((slide, i) => (
            <div
              key={slide.name}
              aria-hidden={i !== index}
              className={`absolute inset-0 transition-opacity duration-700 ${
                i === index ? "opacity-100" : "opacity-0"
              }`}
            >
              <Illustration name={slide.name} className="h-full w-full" />
            </div>
          ))}
        </div>
        <div className="absolute -bottom-3 -left-3 rounded-2xl bg-white px-4 py-2 text-sm shadow-lg">
          <span className="font-bold text-green-700">Free</span> to browse, no
          login needed
        </div>
      </div>

      <div className="mt-6 text-center">
        <p className="min-h-7 font-serif text-lg text-orange-900">
          {SLIDES[index].caption}
        </p>
        <div className="mt-2 flex justify-center gap-2">
          {SLIDES.map((slide, i) => (
            <button
              key={slide.name}
              type="button"
              onClick={() => setIndex(i)}
              aria-label={`Show slide ${i + 1}: ${slide.caption}`}
              className={`h-2.5 rounded-full transition-all ${
                i === index
                  ? "w-6 bg-orange-700"
                  : "w-2.5 bg-orange-200 hover:bg-orange-300"
              }`}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
