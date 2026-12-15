DEDUCTIONS = {"SYNTAX": 10, "DATA_STRUCTURE": 15, "ALGORITHM": 20, "COMPLEXITY": 5}


def score(maximum: int, deductions: list[int], final_correct: bool | None) -> int | None:
    if final_correct is None:
        return None
    if not final_correct:
        return 0
    return max(0, maximum - sum(deductions))


def complexity_hint_eligible(*, correctness_verified: bool, has_meaningful_inefficiency: bool, target_known: bool) -> bool:
    return correctness_verified and has_meaningful_inefficiency and target_known

