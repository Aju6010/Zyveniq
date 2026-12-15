import PublicLayout from "@/components/PublicLayout";

export default function PrivacyPage() {
  return (
    <PublicLayout eyebrow="PRIVACY NOTICE · PILOT" title="Your learning data, clearly explained." description="A straightforward overview of the information Zyveniq stores and how connected services are used.">
      <div className="legal-copy">
        <section><h2>Information in your workspace</h2><p>Zyveniq stores your name, email, password hash, group memberships, saved solution plans, source submissions, hint history, and practice results in the configured application database.</p></section>
        <section><h2>Connected services</h2><p>If a Judge0 runner or AI provider is configured, code, test input, and the limited tutoring context needed for a request are sent to that provider. Review its data handling terms before enabling it. Provider secrets remain on the API server.</p></section>
        <section><h2>Current pilot limits</h2><p>The pilot does not yet provide account deletion, data export, configurable retention, password recovery, or an email contact flow. Avoid using real student records until those controls are available.</p></section>
      </div>
    </PublicLayout>
  );
}
