"""Self-loop execution profile ledger (§15.7 (spec/protocol-v1.0.md)).

An append-only JSONL ledger for one self-loop run:

  line 1  {"type": "start", "criteria_sha256": "...", "created_at": "...", "prev": ""}
  line N  {"type": "iteration", "iteration": 1, "criterion_id": "...",
           "action": "...", "evidence_ref": "...", "verdict": "satisfied|unsatisfied|no-progress|blocked",
           "precondition_state": "ok|expired", "next": "continue|escalate|stop",
           "criteria_sha256": "...", "prev": "<sha256 of previous line>"}

`check_ledger` enforces the mechanical rules of §15.7:
- required fields and enumerated values;
- append-only hash chain + consecutive iteration numbers;
- criteria digest frozen across the whole loop (and unchanged on disk if given);
- no-progress: two consecutive identical (criterion_id, verdict, evidence_ref) results
  cannot continue; `no-progress` / `blocked` cannot continue;
- `satisfied` must go to review (escalate/stop, never continue);
- an expired precondition suspends the criterion (no continue);
- a host-declared iteration budget is a hard stop.

This module does NOT grant `confirmed`: anything outside the enumerated verdicts is
rejected, and no operation writes a confidence status.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERDICTS = ("satisfied", "unsatisfied", "no-progress", "blocked")
PRECONDITION_STATES = ("ok", "expired")
NEXT_ACTIONS = ("continue", "escalate", "stop")

ITERATION_REQUIRED = (
    "iteration",
    "criterion_id",
    "action",
    "evidence_ref",
    "verdict",
    "precondition_state",
    "next",
    "criteria_sha256",
    "prev",
)


def criteria_digest(path: Path) -> str:
    """Return the sha256 of the frozen acceptance-criteria artifact."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _canonical(record: Dict[str, Any]) -> str:
    return json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _record_hash(record: Dict[str, Any]) -> str:
    return hashlib.sha256(_canonical(record).encode("utf-8")).hexdigest()


def read_ledger(path: Path) -> List[Dict[str, Any]]:
    """Read a JSONL ledger. Raises ValueError on malformed lines."""
    records: List[Dict[str, Any]] = []
    text = Path(path).read_text(encoding="utf-8")
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"line {lineno}: not valid JSON: {exc.msg}") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"line {lineno}: record must be a JSON object")
        records.append(obj)
    return records


def start_ledger(path: Path, criteria_path: Path) -> Dict[str, Any]:
    """Create a new ledger with a start record. Refuses to overwrite."""
    target = Path(path)
    if target.exists() and target.read_text(encoding="utf-8").strip():
        raise ValueError(f"ledger already exists and is non-empty: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "type": "start",
        "criteria_sha256": criteria_digest(criteria_path),
        "criteria_path": str(Path(criteria_path).resolve()),
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "prev": "",
    }
    with target.open("a", encoding="utf-8") as fh:
        fh.write(_canonical(record) + "\n")
    return record


def _start_record(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    if not records:
        raise ValueError("ledger is empty — no start record")
    first = records[0]
    if first.get("type") != "start":
        raise ValueError("first record must be type=start")
    if not isinstance(first.get("criteria_sha256"), str) or not first["criteria_sha256"]:
        raise ValueError("start record missing criteria_sha256")
    return first


def append_record(
    path: Path,
    criterion_id: str,
    action: str,
    evidence_ref: str,
    verdict: str,
    precondition_state: str,
    next_action: str,
    max_iterations: int = 10,
) -> Dict[str, Any]:
    """Append one iteration record after the mechanical checks."""
    records = read_ledger(Path(path))
    start = _start_record(records)
    ok, messages = check_ledger(Path(path), max_iterations=10**9, _records=records)
    if not ok:
        raise ValueError("ledger already violates §15.7: " + "; ".join(messages))
    iteration = sum(1 for r in records if r.get("type") == "iteration") + 1
    record = {
        "type": "iteration",
        "iteration": iteration,
        "criterion_id": criterion_id,
        "action": action,
        "evidence_ref": evidence_ref,
        "verdict": verdict,
        "precondition_state": precondition_state,
        "next": next_action,
        "criteria_sha256": start["criteria_sha256"],
        "prev": _record_hash(records[-1]),
    }
    ok, messages = _validate_iteration_record(record, start["criteria_sha256"])
    if not ok:
        raise ValueError("invalid iteration record: " + "; ".join(messages))
    # Also reject a record that would immediately violate the loop rules.
    prospective = records + [record]
    ok, messages = check_ledger(Path(path), max_iterations=max_iterations, _records=prospective)
    if not ok:
        raise ValueError("record would violate §15.7: " + "; ".join(messages))
    with Path(path).open("a", encoding="utf-8") as fh:
        fh.write(_canonical(record) + "\n")
    return record


def _validate_iteration_record(record: Dict[str, Any], criteria_sha256: str) -> Tuple[bool, List[str]]:
    messages: List[str] = []
    for field in ITERATION_REQUIRED:
        if field not in record:
            messages.append(f"missing field {field!r}")
    if messages:
        return False, messages
    if record.get("type") != "iteration":
        messages.append("record type must be 'iteration'")
    if not isinstance(record["iteration"], int) or isinstance(record["iteration"], bool) or record["iteration"] < 1:
        messages.append("iteration must be a positive integer")
    for field in ("criterion_id", "action", "evidence_ref"):
        if not isinstance(record[field], str) or not record[field]:
            messages.append(f"{field} must be a non-empty string")
    if record["verdict"] not in VERDICTS:
        messages.append(f"verdict must be one of {VERDICTS}, got {record['verdict']!r}")
    if record["precondition_state"] not in PRECONDITION_STATES:
        messages.append(f"precondition_state must be one of {PRECONDITION_STATES}")
    if record["next"] not in NEXT_ACTIONS:
        messages.append(f"next must be one of {NEXT_ACTIONS}")
    if record["criteria_sha256"] != criteria_sha256:
        messages.append("criteria_sha256 differs from the frozen start record (criteria modified)")
    return (not messages), messages


def check_ledger(
    path: Path,
    criteria_path: Optional[Path] = None,
    max_iterations: int = 10,
    _records: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[bool, List[str]]:
    """Validate a ledger. Returns (ok, messages)."""
    messages: List[str] = []
    try:
        records = _records if _records is not None else read_ledger(Path(path))
    except (OSError, ValueError) as exc:
        return False, [str(exc)]
    try:
        start = _start_record(records)
    except ValueError as exc:
        return False, [str(exc)]
    if start.get("prev") != "":
        messages.append("start record prev must be empty")
    criteria_sha256 = start["criteria_sha256"]

    if criteria_path is None:
        stored = start.get("criteria_path")
        if isinstance(stored, str) and stored:
            criteria_path = Path(stored)

    if criteria_path is not None:
        try:
            current = criteria_digest(Path(criteria_path))
        except OSError as exc:
            return False, [f"cannot read criteria artifact: {exc} (stored path comes from the ledger start record; pass --criteria to override)"]
        if current != criteria_sha256:
            messages.append("acceptance criteria file changed since loop start (frozen criteria violated)")

    # hash chain + consecutive iterations
    prev_record: Optional[Dict[str, Any]] = None
    expected_iteration = 1
    iterations: List[Dict[str, Any]] = []
    for index, record in enumerate(records):
        if index == 0:
            prev_record = record
            continue
        ok, msgs = _validate_iteration_record(record, criteria_sha256)
        if not ok:
            messages.extend(f"line {index + 1}: {m}" for m in msgs)
        if prev_record is not None and record.get("prev") != _record_hash(prev_record):
            messages.append(f"line {index + 1}: prev hash does not match previous record (ledger not append-only)")
        if record.get("iteration") != expected_iteration:
            messages.append(f"line {index + 1}: iteration must be {expected_iteration}, got {record.get('iteration')!r}")
        expected_iteration += 1
        prev_record = record
        iterations.append(record)

    # per-rule checks
    last_by_criterion: Dict[str, Dict[str, Any]] = {}
    for record in iterations:
        verdict = record.get("verdict")
        nxt = record.get("next")
        criterion = record.get("criterion_id")
        if nxt == "continue":
            if verdict == "satisfied":
                messages.append(f"iteration {record.get('iteration')}: satisfied must not continue (needs independent review)")
            if verdict in ("no-progress", "blocked"):
                messages.append(f"iteration {record.get('iteration')}: {verdict} must not continue")
            if record.get("precondition_state") == "expired":
                messages.append(f"iteration {record.get('iteration')}: expired precondition suspends the criterion — cannot continue")
            prior = last_by_criterion.get(criterion)
            if (
                prior is not None
                and prior.get("verdict") == "unsatisfied"
                and verdict == "unsatisfied"
                and prior.get("evidence_ref") == record.get("evidence_ref")
            ):
                messages.append(
                    f"iteration {record.get('iteration')}: no progress — same criterion failed with the same evidence twice; escalate"
                )
        last_by_criterion[criterion] = record

    if len(iterations) > max_iterations:
        messages.append(f"iteration count {len(iterations)} exceeds host budget {max_iterations}")

    return (not messages), messages


def summarize_ledger(path: Path) -> Dict[str, Any]:
    """Return a small summary for CLI output."""
    records = read_ledger(Path(path))
    iterations = [r for r in records if r.get("type") == "iteration"]
    by_verdict: Dict[str, int] = {}
    for record in iterations:
        key = str(record.get("verdict"))
        by_verdict[key] = by_verdict.get(key, 0) + 1
    return {
        "iterations": len(iterations),
        "by_verdict": by_verdict,
        "next_actions": sorted({str(r.get("next")) for r in iterations}),
    }
