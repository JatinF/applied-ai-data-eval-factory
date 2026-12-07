# Evaluation factory upgrades

Committed scores stay in `reports/baseline_metrics.json`. This pass adds tracking, gates, and export around those numbers. It does not retune models.

| Item | Status on this host |
| --- | --- |
| MLflow GenAI experiment tracking | Local JSON (`reports/mlflow_local.json`). Databricks MLflow not-run |
| MLflow Tracing for agent execution | Local traces (`reports/traces/heldout_46.jsonl`). Native tracing not-run |
| Native Databricks evaluation | not-run (`DATABRICKS_HOST` unset) |
| Hosted LLM evaluation | blocked or not-run; credentials are not sent |
| Versioned datasets in Unity Catalog | not-run; sketch in `resources/unity_catalog_eval.sql` |
| Trace-to-evaluation dataset | 46 held-out ids from `benchmark_v2.jsonl` |
| Retrieval Recall@K, MRR, nDCG | Already measured on the same 46 cases (0.9022 / 0.8565 / 0.8576) |
| Faithfulness and citation | Already measured (prompt groundedness 0.5000 → 1.0000) |
| Tool-call accuracy and arguments | Already measured (tool selection 0.8696 → 0.8261; arguments 1.0000) |
| Human-reviewed failure adjudication | Programmed reviewers only; not a human panel |
| A/B model and prompt comparisons | Frozen V1 vs V2 on identical test ids |
| Automated CI/CD regression | Existing `check-regression` plus this export |
| Model promotion and rollback | `reports/promotion.json`; serve `guarded_agent` |
| Token consumption and inference cost | tokens 0, cost none |
| Benchmark evidence for executives | `reports/executive.md` |

Companion Mosaic lab scores are foreign and must not replace these 46-case metrics.
