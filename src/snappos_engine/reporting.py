from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def build_daily_markdown_report(evaluations: list[dict[str, Any]]) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    total = len(evaluations)
    counts = {}
    for e in evaluations:
        counts[e.get("decision", "UNKNOWN")] = counts.get(e.get("decision", "UNKNOWN"), 0) + 1

    lines = [
        "# SnapOS Daily Control Report",
        "",
        f"Generated: {ts}",
        f"Universe evaluated: {total}",
        "",
        "## Decision Distribution",
    ]
    for k in sorted(counts.keys()):
        pct = (counts[k] / total * 100) if total else 0
        lines.append(f"- {k}: {counts[k]} ({pct:.1f}%)")

    lines += ["", "## Top Survivors (Pass/Watch)"]
    survivors = [e for e in evaluations if e.get("decision") in {"TIER_A_PASS", "TIER_B_WATCH"}]
    if not survivors:
        lines.append("- None")
    for e in survivors[:10]:
        c = e.get("company", {})
        lines.append(
            f"- {c.get('ticker')} | {c.get('primary_state')} | {e.get('decision')} | drift={(e.get('drift') or {}).get('drift_score')}"
        )

    lines += ["", "## Escalations"]
    escalations = [e for e in evaluations if e.get("decision") == "ESCALATE_FOR_MORE_EVIDENCE"]
    if not escalations:
        lines.append("- None")
    for e in escalations[:10]:
        c = e.get("company", {})
        lines.append(f"- {c.get('ticker')}: {e.get('decision_reason')}")

    lines += ["", "## Notes", "- Fail-close remains default behavior."]
    return "\n".join(lines) + "\n"


def build_delta_markdown_report(current: list[dict[str, Any]], previous: list[dict[str, Any]]) -> str:
    prev_by_ticker = {(e.get("company") or {}).get("ticker"): e for e in previous}
    lines = ["# SnapOS Delta Report", "", "## State/Decision Changes"]
    changes = 0

    for e in current:
        ticker = (e.get("company") or {}).get("ticker")
        prev = prev_by_ticker.get(ticker)
        if not prev:
            continue
        prev_state = (prev.get("company") or {}).get("primary_state")
        curr_state = (e.get("company") or {}).get("primary_state")
        prev_dec = prev.get("decision")
        curr_dec = e.get("decision")
        if prev_state != curr_state or prev_dec != curr_dec:
            changes += 1
            lines.append(f"- {ticker}: state {prev_state} -> {curr_state}, decision {prev_dec} -> {curr_dec}")

    if changes == 0:
        lines.append("- No changes")

    lines += ["", "## New Escalations"]
    for e in current:
        ticker = (e.get("company") or {}).get("ticker")
        prev = prev_by_ticker.get(ticker)
        if e.get("decision") == "ESCALATE_FOR_MORE_EVIDENCE" and (not prev or prev.get("decision") != "ESCALATE_FOR_MORE_EVIDENCE"):
            lines.append(f"- {ticker}: {e.get('decision_reason')}")

    return "\n".join(lines) + "\n"
