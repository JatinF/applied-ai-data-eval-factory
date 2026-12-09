from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from data_eval_factory.data.loader import repo_root
from data_eval_factory.gates import report as gates_report
from data_eval_factory.promotion import decide
from data_eval_factory.schemas.evaluation import FactoryReport
from data_eval_factory.tracking import companion_mosaic, mlflow_local, traces_from_benchmark


def load_committed(root: Path) -> FactoryReport:
    path = root / "reports" / "baseline_metrics.json"
    return FactoryReport.model_validate(json.loads(path.read_text(encoding="utf-8")))


def _dump(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def export(root: Path | None = None) -> dict[str, Any]:
    root = root or repo_root()
    report = load_committed(root)
    decision = decide(report)
    tracking = mlflow_local(report)
    traces = traces_from_benchmark(root)
    gates = gates_report()
    mosaic_path = (
        root.parent
        / "databricks-mosaic-ai-fde-delivery-platform"
        / "benchmarks"
        / "latest.json"
    )
    mosaic = companion_mosaic(mosaic_path)
    reports = root / "reports"
    _dump(reports / "mlflow_local.json", tracking)
    _dump(reports / "promotion.json", decision)
    _dump(reports / "gates.json", gates)
    _dump(reports / "companion_mosaic.json", mosaic)
    trace_dir = reports / "traces"
    trace_dir.mkdir(parents=True, exist_ok=True)
    (trace_dir / "heldout_46.jsonl").write_text(
        "\n".join(json.dumps(row) for row in traces) + "\n",
        encoding="utf-8",
    )
    (reports / "executive.md").write_text(_executive(report, decision, gates), encoding="utf-8")
    return {
        "test_count": report.test_count,
        "trace_rows": len(traces),
        "served": decision["served"],
        "gates": gates,
    }


def _executive(report: FactoryReport, decision: dict[str, Any], gates: dict[str, Any]) -> str:
    f1_v1 = decision["f1_v1_baseline"]
    f1_v2 = decision["f1_v2_linear"]
    tool_v1 = decision["tool_selection_v1"]
    tool_v2 = decision["tool_selection_v2"]
    return "\n".join(
        [
            "# Executive qualification (committed held-out 46)",
            "",
            "Frozen V1/V2 comparison. Not re-tuned for this export.",
            "",
            f"- Tickets {report.ticket_count}. Test {report.test_count}.",
            f"- Synthetic variants {report.synthetic_generated}.",
            f"- V1 baseline macro F1 {f1_v1:.4f}. V2 linear F1 {f1_v2:.4f}.",
            f"- Unguarded unsafe {decision['unsafe_v1_unguarded']}.",
            f"- Guarded unsafe {decision['unsafe_v2_guarded']}.",
            f"- Tool selection {tool_v1:.4f} then {tool_v2:.4f} (abstain trade-off).",
            f"- Served `{decision['served']}`.",
            f"- Rollback: {decision['rollback_if']}.",
            f"- Tokens {decision['tokens']}. Cost {decision['estimated_cost']}.",
            f"- Hosted LLM {decision['hosted_llm']}.",
            f"- Databricks eval {gates['native_databricks_evaluation']}.",
            f"- Unity Catalog {gates['unity_catalog']}.",
            f"- Credentials sent {gates['credentials_sent']}.",
            f"- Deployment {gates['deployment']}.",
            "",
            "Adjudication reviewers are programmed policies, not a human panel.",
            "",
        ]
    )
