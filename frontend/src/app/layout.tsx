import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Zyveniq — Learn with purpose. Prove your potential.",
  description: "A focused coding practice space to plan, build, and prove your problem-solving skills.",
  icons: { icon: "/zyveniq-mark.png" },
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en"><body>{children}</body></html>
  );
}
