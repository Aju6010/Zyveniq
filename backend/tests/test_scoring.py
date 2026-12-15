from app.services.scoring import complexity_hint_eligible, score


def test_hint_categories_follow_default_deductions():
    assert score(100, [10, 15, 20, 5], True) == 50
    assert score(100, [10, 15, 20, 5, 5], True) == 45


def test_incorrect_final_solution_overrides_deductions():
    assert score(100, [10], False) == 0
    assert score(100, [], False) == 0


def test_score_is_never_negative_and_waits_for_final_result():
    assert score(50, [80], True) == 0
    assert score(50, [10], None) is None


def test_complexity_only_requires_all_evidence_gates():
    assert complexity_hint_eligible(correctness_verified=True, has_meaningful_inefficiency=True, target_known=True)
    assert not complexity_hint_eligible(correctness_verified=False, has_meaningful_inefficiency=True, target_known=True)
    assert not complexity_hint_eligible(correctness_verified=True, has_meaningful_inefficiency=False, target_known=True)
    assert not complexity_hint_eligible(correctness_verified=True, has_meaningful_inefficiency=True, target_known=False)


def test_unconfigured_execution_provider_fails_closed(monkeypatch):
    import asyncio
    from fastapi import HTTPException
    from app.services import runner

    monkeypatch.setattr(runner, "JUDGE0_URL", "")
    try:
        asyncio.run(runner.execute("python", "print('must not run in API')"))
    except HTTPException as error:
        assert error.status_code == 503
        assert "not configured" in error.detail
    else:
        raise AssertionError("An unconfigured runner must not fabricate code execution.")

