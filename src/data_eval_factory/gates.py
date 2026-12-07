"""Native Databricks and hosted-LLM gates. This module does not send credentials."""

from __future__ import annotations

import os
from collections.abc import Mapping

NOTICE = "SYNTHETIC_TICKETS_NOT_A_CUSTOMER_EXPORT"


def report(env: Mapping[str, str] | None = None) -> dict[str, str]:
    source = os.environ if env is None else env
    hosted = source.get("XAI_API_KEY") or source.get("OPENAI_API_KEY")
    hosted = hosted or source.get("DATABRICKS_TOKEN")
    if hosted:
        hosted_status = "blocked"
    else:
        hosted_status = "not-run"
    workspace = source.get("DATABRICKS_HOST", "").strip()
    return {
        "notice": NOTICE,
        "databricks_workspace": "not-run" if workspace == "" else "blocked",
        "unity_catalog": "not-run",
        "mlflow_databricks": "not-run",
        "mlflow_local": "json-files",
        "native_databricks_evaluation": "not-run",
        "hosted_llm": hosted_status,
        "credentials_sent": "false",
        "deployment": "NO-GO",
    }
