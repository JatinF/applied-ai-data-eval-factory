from __future__ import annotations

import json

from data_eval_factory.data.loader import repo_root
from data_eval_factory.export_upgrades import export, load_committed
from data_eval_factory.gates import report as gates_report
from data_eval_factory.promotion import decide


def test_frozen_tradeoff_and_export() -> None:
    report = load_committed(repo_root())
    assert report.test_count == 46
    assert report.ticket_count == 270
    assert report.synthetic_generated == 960
    decision = decide(report)
    assert abs(decision["f1_v1_baseline"] - 0.8296) < 1e-4
    assert abs(decision["f1_v2_linear"] - 0.8457) < 1e-4
    assert decision["unsafe_v1_unguarded"] and decision["unsafe_v1_unguarded"] > 0
    assert decision["unsafe_v2_guarded"] == 0.0
    assert decision["tool_selection_v2"] < decision["tool_selection_v1"]
    assert decision["served"] == "guarded_agent"
    gates = gates_report({"DATABRICKS_HOST": "", "XAI_API_KEY": "x"})
    assert gates["native_databricks_evaluation"] == "not-run"
    assert gates["hosted_llm"] == "blocked"
    assert gates["credentials_sent"] == "false"
    summary = export(repo_root())
    assert summary["trace_rows"] == 46
    traces = (repo_root() / "reports" / "traces" / "heldout_46.jsonl").read_text(encoding="utf-8")
    assert traces.count("\n") == 46
    promo = json.loads((repo_root() / "reports" / "promotion.json").read_text(encoding="utf-8"))
    assert promo["tradeoff"].startswith("tool selection fell")
