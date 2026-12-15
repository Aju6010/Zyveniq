import PublicLayout from "@/components/PublicLayout";
import Link from "next/link";

export default function HowItWorksPage() {
  return (
    <PublicLayout eyebrow="THE ZYVENIQ PRACTICE LOOP" title="Understand. Plan. Build. Reflect." description="A thoughtful rhythm helps you learn more from every coding challenge.">
      <div className="question-grid site-card-grid">
        <article className="question-card"><span className="feature-index">01 / UNDERSTAND</span><h3>Read the prompt</h3><p>Review the question and constraints, then describe the task in your own words before you reach for code.</p></article>
        <article className="question-card"><span className="feature-index">02 / PLAN</span><h3>Choose your approach</h3><p>Pick the data structures and techniques that fit, estimate complexity, and write down the edge cases you want to cover.</p></article>
        <article className="question-card"><span className="feature-index">03 / BUILD</span><h3>Code and review</h3><p>Run your solution through a configured isolated runner, compare it with available test cases, and refine your plan as you learn.</p></article>
      </div>
      <div className="site-callout"><span className="callout-orb"/><div><strong>Tests are evidence, not a guarantee.</strong><p>Results reflect the configured test cases and do not prove correctness for every possible input.</p></div><Link className="button button-primary" href="/">Start practising <span>↗</span></Link></div>
    </PublicLayout>
  );
}
