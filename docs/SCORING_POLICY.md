# Scoring policy v1

Each question has a maximum score (default 100). In `assessment` mode, each delivered hint contributes one immutable ledger event: `SYNTAX` 10, `DATA_STRUCTURE` 15, `ALGORITHM` 20, `COMPLEXITY` 5 points. In learning mode, hint records are not charged. Independent mode blocks hint requests.

For a final correctness result `C`, the score is unknown while `C` is unknown; it is 0 when `C` is false; otherwise it is `max(0, maximum - sum(ledger deductions))`. The latest final submission is the scoring result. Intermediate runs are not final. Ledger entries are linked uniquely to a hint event. The policy version is stored on every deduction.

Worked example: max 100; syntax ×2 (20), data structure ×1 (15), complexity ×1 (5) → correct 60, incorrect 0. Points cannot go below zero. The current UI creates learning attempts; formal assessment setup and assessment scoring UI remain incomplete.
