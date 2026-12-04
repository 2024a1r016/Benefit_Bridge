"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import Icon from "@/components/Icon";
import { clearToken, getToken } from "@/lib/auth";

const LINKS = [
  { href: "/schemes", label: "Schemes", auth: false },
  { href: "/recommendations", label: "Matches", auth: true },
  { href: "/chat", label: "AI Agent", auth: true },
  { href: "/saved", label: "Saved", auth: true },
  { href: "/applications", label: "Tracker", auth: true },
  { href: "/profile", label: "Profile", auth: true },
  { href: "/dashboard", label: "Dashboard", auth: true },
];

function Stripe() {
  // Saffron, white and green: a quiet nod to the tricolour.
  return <div className="h-1 w-full bg-gradient-to-r from-orange-500 via-orange-50 to-green-600" />;
}

function NavInner() {
  const pathname = usePathname();
  const router = useRouter();
  const [loggedIn, setLoggedIn] = useState(false);

  useEffect(() => {
    setLoggedIn(Boolean(getToken()));
  }, [pathname]);

  function logout() {
    clearToken();
    setLoggedIn(false);
    router.push("/login");
  }

  const base = "rounded-lg px-2.5 py-1.5 text-sm transition";
  const idle = "text-gray-700 hover:bg-orange-50 hover:text-orange-800";
  const active = "bg-orange-100 font-medium text-orange-900";

  return (
    <header className="sticky top-0 z-10 bg-white/95 shadow-sm backdrop-blur">
      <Stripe />
      <nav className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-2 px-4 py-3">
        <Link href="/" className="flex items-center gap-2.5">
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-orange-500 to-green-600 text-white shadow-sm">
            <Icon name="shield" className="h-5 w-5" />
          </span>
          <span className="font-serif text-lg font-semibold text-orange-900">
            Citizen Benefit Navigator
          </span>
        </Link>
        <div className="flex flex-wrap items-center gap-1">
          {LINKS.filter((l) => !l.auth || loggedIn).map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className={`${base} ${pathname.startsWith(l.href) ? active : idle}`}
            >
              {l.label}
            </Link>
          ))}
          {loggedIn ? (
            <button onClick={logout} className={`${base} ${idle}`}>
              Log out
            </button>
          ) : (
            <>
              <Link href="/login" className={`${base} ${idle}`}>
                Log in
              </Link>
              <Link
                href="/register"
                className="rounded-lg bg-orange-700 px-3.5 py-1.5 text-sm font-medium text-white shadow-sm transition hover:bg-orange-800"
              >
                Register
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}

export default function Nav() {
  return (
    <Suspense fallback={<header className="h-16 bg-white shadow-sm" />}>
      <NavInner />
    </Suspense>
  );
}
