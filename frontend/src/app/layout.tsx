import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import Nav from "@/components/Nav";

export const metadata: Metadata = {
  title: "Citizen Benefit Navigator",
  description:
    "Discover Indian government schemes. Informational only, not an official eligibility decision.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen">
        <Nav />
        <main className="mx-auto max-w-5xl px-4 py-8">{children}</main>
        <footer className="mt-10 border-t border-orange-100 bg-white/70">
          <div className="mx-auto max-w-5xl px-4 py-6 text-xs text-gray-500">
            Informational tool only. Not an official government eligibility
            decision. Always confirm details on the official website.{" "}
            <Link href="/privacy" className="font-medium text-orange-800 underline">
              Privacy and disclaimer
            </Link>
          </div>
        </footer>
      </body>
    </html>
  );
}
