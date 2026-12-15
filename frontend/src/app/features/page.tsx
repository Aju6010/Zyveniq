import PublicLayout from "@/components/PublicLayout";
import Link from "next/link";

export default function FeaturesPage() {
  return (
    <PublicLayout eyebrow="A PRACTICE SPACE BUILT FOR PROGRESS" title="Learn skills that hold up under pressure." description="Zyveniq brings planning, coding practice, and evidence of progress into one focused learning workspace.">
      <div className="question-grid site-card-grid">
        <article className="question-card"><span className="feature-index">01 / THINK</span><h3>Plan before you code</h3><p>Record your understanding, approach, data structures, complexity estimate, and edge cases. Keep revisions as your thinking improves.</p></article>
        <article className="question-card"><span className="feature-index">02 / PRACTICE</span><h3>Build with feedback</h3><p>Work through real coding challenges, run your solution with an isolated service, and request guided hints when an AI tutor is configured.</p></article>
        <article className="question-card"><span className="feature-index">03 / PROGRESS</span><h3>Grow together</h3><p>Create a learning group, invite members with a private join code, and see how practice is taking shape across your team.</p></article>
      </div>
      <div className="site-callout"><span className="callout-orb"/><div><strong>Learn with purpose. Prove your potential.</strong><p>Make your problem-solving process visible, one challenge at a time.</p></div><Link className="button button-primary" href="/">Explore the workspace <span>↗</span></Link></div>
    </PublicLayout>
  );
}
