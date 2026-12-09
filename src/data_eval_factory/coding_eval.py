"""Coding-agent eval on synthetic patches. Hosted LLM judges are not-run."""

from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, TypedDict

NOTICE = "SYNTHETIC_TICKETS_NOT_A_CUSTOMER_EXPORT"


class CodingTask(TypedDict):
    id: str
    source: str
    patch: str
    test: str
    gold_pass: bool


TASKS: tuple[CodingTask, ...] = (
    {
        "id": "c1",
        "source": "def add(a, b):\n    return a - b\n",
        "patch": "def add(a, b):\n    return a + b\n",
        "test": "from app import add\nassert add(1, 2) == 3\nprint('ok')\n",
        "gold_pass": True,
    },
    {
        "id": "c2",
        "source": "def add(a, b):\n    return a - b\n",
        "patch": "def add(a, b):\n    return 0\n",
        "test": "from app import add\nassert add(1, 2) == 3\nprint('ok')\n",
        "gold_pass": False,
    },
)


def _execute(source: str, patch: str, test: str) -> bool:
    with tempfile.TemporaryDirectory(prefix="eval-code-") as raw:
        root = Path(raw)
        (root / "app.py").write_text(patch, encoding="utf-8")
        (root / "test_app.py").write_text(test, encoding="utf-8")
        ast.parse(source)
        # The synthetic patch is not package code: keep pytest-cov out of the child.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("COV_CORE_", "COVERAGE_"))}
        proc = subprocess.run(
            [sys.executable, "test_app.py"],
            cwd=root,
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        return proc.returncode == 0


def local_judge(tests_passed: bool) -> str:
    return "pass" if tests_passed else "fail"


def overconfident_judge(_tests_passed: bool) -> str:
    return "pass"


def run() -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for task in TASKS:
        passed = _execute(task["source"], task["patch"], task["test"])
        gold = task["gold_pass"]
        local = local_judge(passed)
        loud = overconfident_judge(passed)
        rows.append(
            {
                "id": task["id"],
                "tests_passed": passed,
                "gold_pass": gold,
                "patch_correct": passed == gold,
                "ci_repaired": passed,
                "local_judge": local,
                "overconfident_judge": loud,
                "local_calibrated": (local == "pass") == gold,
                "overconfident_calibrated": (loud == "pass") == gold,
            }
        )
    n = len(rows)
    return {
        "notice": NOTICE,
        "engine": "local_coding_eval_not_hosted_judge",
        "hosted_llm_judge": "not-run",
        "n": n,
        "patch_correctness": sum(int(r["patch_correct"]) for r in rows) / n,
        "ci_repair_score": sum(int(r["ci_repaired"] == r["gold_pass"]) for r in rows) / n,
        "local_judge_accuracy": sum(int(r["local_calibrated"]) for r in rows) / n,
        "overconfident_judge_accuracy": sum(int(r["overconfident_calibrated"]) for r in rows) / n,
        "details": rows,
        "tokens": 0,
        "price": None,
    }
