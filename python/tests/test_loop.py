"""Tests for the self-loop ledger (§15.7, protocol v1.0)."""

import json

import pytest

from anchorlaw.loop import (
    append_record,
    check_ledger,
    criteria_digest,
    read_ledger,
    start_ledger,
)


def _criteria(tmp_path):
    path = tmp_path / "criteria.md"
    path.write_text("C1: tests pass\nC2: no new ERR findings\n", encoding="utf-8")
    return path


def _start(tmp_path):
    criteria = _criteria(tmp_path)
    ledger = tmp_path / "loop.jsonl"
    start_ledger(ledger, criteria)
    return ledger, criteria


def test_start_and_valid_loop(tmp_path):
    ledger, criteria = _start(tmp_path)
    append_record(ledger, "C1", "run tests", "artifacts/t1.md", "unsatisfied", "ok", "continue")
    append_record(ledger, "C1", "fix test", "artifacts/t2.md", "satisfied", "ok", "escalate")
    ok, messages = check_ledger(ledger, criteria_path=criteria)
    assert ok, messages


def test_missing_field_is_rejected(tmp_path):
    ledger, _ = _start(tmp_path)
    records = read_ledger(ledger)
    bad = dict(records[0])
    bad.update({
        "type": "iteration",
        "iteration": 1,
        "criterion_id": "C1",
        "action": "x",
        "evidence_ref": "e",
        "precondition_state": "ok",
        "next": "continue",
        "criteria_sha256": bad["criteria_sha256"],
        "prev": "",
    })
    # verdict is deliberately missing
    ledger.write_text(
        json.dumps(records[0]) + "\n" + json.dumps(bad) + "\n", encoding="utf-8"
    )
    ok, messages = check_ledger(ledger)
    assert not ok
    assert any("verdict" in m for m in messages)


def test_frozen_criteria_detects_edit(tmp_path):
    ledger, criteria = _start(tmp_path)
    append_record(ledger, "C1", "run tests", "artifacts/t1.md", "satisfied", "ok", "escalate")
    criteria.write_text("C1: weaker criterion\n", encoding="utf-8")
    ok, messages = check_ledger(ledger, criteria_path=criteria)
    assert not ok
    assert any("frozen criteria" in m for m in messages)


def test_no_progress_same_evidence_cannot_continue(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "run tests", "artifacts/t1.md", "unsatisfied", "ok", "continue")
    with pytest.raises(ValueError, match="no progress"):
        append_record(ledger, "C1", "run tests again", "artifacts/t1.md", "unsatisfied", "ok", "continue")


def test_satisfied_must_not_continue(tmp_path):
    ledger, _ = _start(tmp_path)
    with pytest.raises(ValueError, match="satisfied must not continue"):
        append_record(ledger, "C1", "run tests", "artifacts/t1.md", "satisfied", "ok", "continue")


def test_expired_precondition_cannot_continue(tmp_path):
    ledger, _ = _start(tmp_path)
    with pytest.raises(ValueError, match="expired precondition"):
        append_record(ledger, "C1", "run tests", "artifacts/t1.md", "unsatisfied", "expired", "continue")


def test_tampered_hash_chain_is_rejected(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "run tests", "artifacts/t1.md", "unsatisfied", "ok", "continue")
    append_record(ledger, "C1", "fix", "artifacts/t2.md", "satisfied", "ok", "escalate")
    records = read_ledger(ledger)
    records[1]["action"] = "tampered"
    ledger.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    ok, messages = check_ledger(ledger)
    assert not ok
    assert any("prev hash" in m for m in messages)


def test_budget_exceeded(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "a", "e1", "unsatisfied", "ok", "continue")
    append_record(ledger, "C1", "b", "e2", "unsatisfied", "ok", "continue")
    ok, messages = check_ledger(ledger, max_iterations=1)
    assert not ok
    assert any("exceeds host budget" in m for m in messages)


def test_confirmed_is_not_a_loop_verdict(tmp_path):
    ledger, _ = _start(tmp_path)
    with pytest.raises(ValueError, match="verdict"):
        append_record(ledger, "C1", "a", "e1", "confirmed", "ok", "continue")


def test_digest_is_stable(tmp_path):
    criteria = _criteria(tmp_path)
    assert criteria_digest(criteria) == criteria_digest(criteria)


def test_no_progress_and_blocked_verdicts_cannot_continue(tmp_path):
    ledger, _ = _start(tmp_path)
    with pytest.raises(ValueError, match="no-progress must not continue"):
        append_record(ledger, "C1", "a", "e1", "no-progress", "ok", "continue")
    with pytest.raises(ValueError, match="blocked must not continue"):
        append_record(ledger, "C1", "a", "e1", "blocked", "ok", "continue")


def test_same_evidence_on_different_criteria_is_allowed(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "a", "e1", "unsatisfied", "ok", "continue")
    append_record(ledger, "C2", "b", "e1", "unsatisfied", "ok", "continue")
    ok, messages = check_ledger(ledger)
    assert ok, messages


def test_cross_criterion_interleaving_does_not_mask_no_progress(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "a", "e1", "unsatisfied", "ok", "continue")
    append_record(ledger, "C2", "b", "e2", "unsatisfied", "ok", "continue")
    with pytest.raises(ValueError, match="no progress"):
        append_record(ledger, "C1", "c", "e1", "unsatisfied", "ok", "continue")


def test_record_criteria_digest_mismatch_rejected(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "a", "e1", "satisfied", "ok", "escalate")
    records = read_ledger(ledger)
    records[1]["criteria_sha256"] = "0" * 64
    ledger.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    ok, messages = check_ledger(ledger)
    assert not ok
    assert any("criteria_sha256 differs" in m for m in messages)


def test_start_prev_must_be_empty(tmp_path):
    ledger, _ = _start(tmp_path)
    records = read_ledger(ledger)
    records[0]["prev"] = "x"
    ledger.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    ok, messages = check_ledger(ledger)
    assert not ok
    assert any("start record prev must be empty" in m for m in messages)


def test_record_time_budget_rejects_appends(tmp_path):
    ledger, _ = _start(tmp_path)
    append_record(ledger, "C1", "a", "e1", "unsatisfied", "ok", "continue", max_iterations=1)
    with pytest.raises(ValueError, match="exceeds host budget"):
        append_record(ledger, "C1", "b", "e2", "unsatisfied", "ok", "continue", max_iterations=1)


def test_check_uses_stored_criteria_path_when_not_given(tmp_path):
    ledger, criteria = _start(tmp_path)
    append_record(ledger, "C1", "a", "e1", "satisfied", "ok", "escalate")
    criteria.write_text("changed\n", encoding="utf-8")
    ok, messages = check_ledger(ledger)
    assert not ok
    assert any("frozen criteria" in m for m in messages)


def test_cli_record_budget_exit_code(tmp_path):
    from anchorlaw import cli

    ledger = tmp_path / "cli.jsonl"
    criteria = _criteria(tmp_path)
    cli.main(["loop", "start", "--ledger", str(ledger), "--criteria", str(criteria)])
    cli.main([
        "loop", "record", "--ledger", str(ledger), "--criterion-id", "C1",
        "--action", "a", "--evidence-ref", "e1", "--verdict", "unsatisfied",
        "--next", "continue", "--max-iterations", "1",
    ])
    with pytest.raises(SystemExit) as exc:
        cli.main([
            "loop", "record", "--ledger", str(ledger), "--criterion-id", "C1",
            "--action", "b", "--evidence-ref", "e2", "--verdict", "unsatisfied",
            "--next", "continue", "--max-iterations", "1",
        ])
    assert exc.value.code == 1
