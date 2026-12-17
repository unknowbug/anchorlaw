"""Tests for the self-loop ledger (§15.7, protocol v0.29)."""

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
