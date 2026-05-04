from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .connectors import EdgarConfig, EdgarConnector, MockFilingConnector, MockIdentityConnector, OpenFIGIConnector
from .frontend_view import build_control_room_view
from .pipeline import HarnessOrchestrator, evaluation_to_dict
from .reporting import build_daily_markdown_report, build_delta_markdown_report
from .storage.sqlite_store import SQLiteAuditStore


def main() -> None:
    parser = argparse.ArgumentParser(description="SnapOS Jackpot Engine CLI")
    parser.add_argument("--input", default="data/sample_companies.json", help="Input JSON file")
    parser.add_argument("--persist", action="store_true", help="Persist evaluations and thesis versions to sqlite")
    parser.add_argument("--db", default="data/snappos_engine.db", help="SQLite db path")
    parser.add_argument("--use-mock-connectors", action="store_true", help="Hydrate identity and filing events from mock connectors")
    parser.add_argument("--use-openfigi", action="store_true", help="Resolve identity via OpenFIGI API")
    parser.add_argument("--openfigi-api-key", default=os.getenv("OPENFIGI_API_KEY"), help="OpenFIGI API key (or OPENFIGI_API_KEY env)")
    parser.add_argument("--use-edgar", action="store_true", help="Fetch filing events from SEC EDGAR")
    parser.add_argument("--edgar-user-agent", default=os.getenv("SEC_USER_AGENT", "SnapOSEngine/0.1 dev@example.com"), help="SEC-required user-agent (or SEC_USER_AGENT env)")
    parser.add_argument("--cik-map", default=None, help="JSON file mapping ticker->CIK")
    parser.add_argument("--thesis-diff", nargs=3, metavar=("TICKER","VERSION_A","VERSION_B"), help="Show thesis diff and delta classification")
    parser.add_argument("--list-escalations", action="store_true", help="List open escalations")
    parser.add_argument("--resolve-escalation", nargs=3, metavar=("ID","REVIEWER","NOTE"), help="Resolve escalation")
    parser.add_argument("--export-control-room", default=None, help="Export control room JSON file path")
    parser.add_argument("--export-daily-report", default=None, help="Export daily markdown report path")
    parser.add_argument("--export-delta-report", default=None, help="Export delta markdown report path")
    parser.add_argument("--previous-evaluations", default=None, help="Previous evaluations JSON path for delta report")
    args = parser.parse_args()

    if args.list_escalations:
        store = SQLiteAuditStore(args.db)
        rows = store.list_open_escalations()
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return

    if args.resolve_escalation:
        esc_id, reviewer, note = args.resolve_escalation
        store = SQLiteAuditStore(args.db)
        ok = store.resolve_escalation(int(esc_id), reviewer, note)
        print(json.dumps({"resolved": ok, "id": int(esc_id)}, ensure_ascii=False))
        return

    if args.thesis_diff:
        ticker, va, vb = args.thesis_diff
        store = SQLiteAuditStore(args.db)
        delta = store.diff_thesis_versions(ticker, int(va), int(vb))
        print(json.dumps(delta.__dict__, indent=2, ensure_ascii=False))
        return

    payload = json.loads(Path(args.input).read_text())
    harness = HarnessOrchestrator()
    store = SQLiteAuditStore(args.db) if args.persist else None
    identity = MockIdentityConnector() if args.use_mock_connectors else None
    if args.use_openfigi:
        identity = OpenFIGIConnector(api_key=args.openfigi_api_key)
    filing = MockFilingConnector() if args.use_mock_connectors else None
    edgar = EdgarConnector(EdgarConfig(user_agent=args.edgar_user_agent)) if args.use_edgar else None
    cik_map = json.loads(Path(args.cik_map).read_text()) if args.cik_map else {}

    results = []
    for row in payload:
        if identity is not None:
            sec = identity.resolve(row["company"]["ticker"])
            row.setdefault("company", {})["identity"] = {
                "figi": sec.figi,
                "isin": sec.isin,
                "primary_exchange": sec.primary_exchange,
                "currency": sec.currency,
            }
        if filing is not None:
            ext_events = [e.__dict__ for e in filing.latest_events(row["company"]["ticker"])]
            row["events"] = row.get("events", []) + ext_events
        if edgar is not None:
            ticker = row["company"]["ticker"]
            cik = cik_map.get(ticker)
            if cik:
                edgar_events = [e.__dict__ for e in edgar.latest_events(cik)]
                row["events"] = row.get("events", []) + edgar_events
        evaluation = harness.evaluate_payload(row)
        if store:
            store.save_evaluation(evaluation)
            if evaluation.escalation is not None:
                store.save_escalation(
                    ticker=evaluation.escalation.ticker,
                    reason=evaluation.escalation.reason,
                    severity=evaluation.escalation.severity,
                    conflict_count=evaluation.escalation.conflict_count,
                )
            store.save_thesis_version(
                ticker=evaluation.company.ticker,
                state_primary=evaluation.state_result.primary_state if evaluation.state_result else "UNKNOWN",
                state_secondary=evaluation.state_result.secondary_state if evaluation.state_result else "UNKNOWN",
                change_reason=evaluation.decision_reason,
            )
        results.append(evaluation_to_dict(evaluation))

    if args.export_control_room:
        view = build_control_room_view(results)
        Path(args.export_control_room).write_text(json.dumps(view, indent=2, ensure_ascii=False))
    if args.export_daily_report:
        md = build_daily_markdown_report(results)
        Path(args.export_daily_report).write_text(md)
    if args.export_delta_report and args.previous_evaluations:
        previous = json.loads(Path(args.previous_evaluations).read_text())
        delta_md = build_delta_markdown_report(results, previous)
        Path(args.export_delta_report).write_text(delta_md)
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
