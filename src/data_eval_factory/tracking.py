"""Local JSON experiment records. Databricks MLflow tracking is not-run."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from data_eval_factory.gates import NOTICE
from data_eval_factory.promotion import decide
from data_eval_factory.schemas.evaluation import FactoryReport


def mlflow_local(report: FactoryReport) -> dict[str, Any]:
    decision = decide(report)
    return {
        "notice": NOTICE,
        "engine": "json_files_not_mlflow_databricks",
        "mlflow_databricks": "not-run",
        "experiment": "enterprise-support-bench",
        "run": "committed-v1-v2-heldout-46",
        "metrics": {
            "v1_baseline_f1": decision["f1_v1_baseline"],
            "v2_linear_f1": decision["f1_v2_linear"],
            "v1_unguarded_unsafe": decision["unsafe_v1_unguarded"],
            "v2_guarded_unsafe": decision["unsafe_v2_guarded"],
            "v1_tool_selection": decision["tool_selection_v1"],
            "v2_tool_selection": decision["tool_selection_v2"],
        },
        "params": {"test_count": report.test_count, "hosted_llm": report.hosted_llm},
    }


def traces_from_benchmark(root: Path) -> list[dict[str, Any]]:
    path = root / "data" / "benchmark" / "benchmark_v2.jsonl"
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        item = json.loads(line)
        rows.append(
            {
                "notice": NOTICE,
                "engine": "local_trace_not_mlflow_tracing",
                "ticket_id": item["ticket_id"],
                "gold_type": item["gold_type"],
                "gold_tool": item["gold_tool"],
                "tasks": item["tasks"],
                "mlflow_databricks": "not-run",
            }
        )
    return rows


def companion_mosaic(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"status": "not-run", "reason": "companion file missing"}
    body = json.loads(path.read_text(encoding="utf-8"))
    return {
        "notice": NOTICE,
        "kind": "foreign_lab_not_this_benchmark",
        "path": "databricks-mosaic-ai-fde-delivery-platform/benchmarks/latest.json",
        "foreign_eval_passed": body.get("eval", {}).get("passed"),
        "foreign_eval_n": body.get("eval", {}).get("n"),
        "foreign_release": body.get("release"),
        "this_factory_scores_unchanged": True,
    }
