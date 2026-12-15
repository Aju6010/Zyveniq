# AI behavior

The AI adapter expects an OpenAI-compatible `/chat/completions` endpoint and a JSON response containing category, hint, level, evidence, next action, confidence, and a complexity-only flag. The backend validates category and non-empty hint text and clamps level to 1–5. It maps category to the fixed backend scoring policy; model-proposed deductions are ignored. User/question/code content is bounded and sent as untrusted input. No provider credentials are sent to the browser.

No configured provider produces an HTTP 503 and no hint/score row. Provider or schema errors produce 502 and no hint/score row. AI hints currently require an active learner attempt and respect independent mode. Plan feedback, group summaries, AI request quotas, and provider-specific guarantees are deferred. Do not send hidden tests or expected outputs to the tutor.
