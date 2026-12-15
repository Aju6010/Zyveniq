import type { ReactNode } from "react";
import Link from "next/link";
import Brand from "@/components/Brand";

export default function PublicLayout({
  eyebrow,
  title,
  description,
  children,
}: {
  eyebrow: string;
  title: string;
  description: string;
  children: ReactNode;
}) {
  return (
    <div className="site-shell">
      <header className="site-header">
        <Brand compact />
        <nav aria-label="Site navigation">
          <Link href="/features">Features</Link>
          <Link href="/how-it-works">How it works</Link>
          <Link className="button button-primary button-small" href="/">Open workspace <span>↗</span></Link>
        </nav>
      </header>
      <main className="site-content">
        <header className="site-intro">
          <div className="eyebrow">{eyebrow}</div>
          <h1>{title}</h1>
          <p>{description}</p>
        </header>
        {children}
      </main>
      <footer className="site-footer">
        <Brand compact />
        <p>Learn with purpose. Prove your potential.</p>
        <div><Link href="/privacy">Privacy</Link><Link href="/terms">Terms</Link></div>
      </footer>
    </div>
  );
}
