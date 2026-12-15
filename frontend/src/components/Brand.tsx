import Image from "next/image";
import Link from "next/link";

export default function Brand({ compact = false }: { compact?: boolean }) {
  return (
    <Link className={`brand${compact ? " brand-compact" : ""}`} href="/" aria-label="Zyveniq home">
      <Image className="brand-symbol" src="/zyveniq-mark.png" alt="" width={54} height={42} priority />
      <span className="brand-copy">
        <span className="brand-name">Zyveniq</span>
        {!compact && <span className="brand-tagline">Learn with purpose. Prove your potential.</span>}
      </span>
    </Link>
  );
}
