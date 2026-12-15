import PublicLayout from "@/components/PublicLayout";

export default function TermsPage() {
  return (
    <PublicLayout eyebrow="PILOT TERMS" title="A practice environment for learning." description="Use Zyveniq responsibly while the platform is in pilot development.">
      <div className="legal-copy">
        <section><h2>Use and safety</h2><p>Do not submit secrets, personal data, or harmful code. Code execution requires a separately configured isolated runner; AI tutoring requires a separately configured provider.</p></section>
        <section><h2>Understanding results</h2><p>Scores reflect only the configured test cases and recorded hint policy. They do not prove overall skill, authorship, or qualification for employment. Zyveniq is not ready for high-stakes grading.</p></section>
      </div>
    </PublicLayout>
  );
}
