"""Hand-drawn diagrams for this repository: python docs/diagrams/draw.py

Writes docs/diagrams/sketch-*.svg. Edit the specs here, never the SVGs.
Output is deterministic (seeded jitter).
"""

from pathlib import Path

from sketch import write_all

OUT = Path(__file__).resolve().parent

DIAGRAMS = {
    "sketch-architecture": {
        "title": "Applied AI Data Eval Factory: the data-centric loop",
        "subtitle": "Everything below ran locally on synthetic support tickets. "
        "Dashed boxes (hosted LLM, LoRA) are not-run.",
        "rows": [
            {
                "label": "Label the data",
                "color": "blue",
                "chain": True,
                "boxes": [
                    ("raw", "Raw data", "270 tickets · 12 docs\n175 / 49 / 46 split", "gray"),
                    ("prof", "Profiling", "quality checks", "blue"),
                    ("lfs", "16 labeling functions", "vote or abstain", "blue"),
                    ("lm", "Label model", "local-probabilistic-v1\nno gold used to fit", "blue"),
                    ("adj", "Adjudication", "reviewer A / B policies\nkappa 0.6611", "blue"),
                ],
            },
            {
                "label": "Benchmark, compare, learn from failures",
                "color": "orange",
                "boxes": [
                    ("ref", "Curate + retrain", "→ V2 data", "green"),
                    ("fail", "Failure taxonomy", "label · retrieval\ndraft · tool", "orange"),
                    ("sys", "Systems compared", "same 46 test ids", "orange"),
                    ("bench", "Benchmark", "EnterpriseSupportBench\n5 task families", "orange"),
                    ("syn", "Synthetic rows", "960 templated\n321 approved", "orange"),
                ],
            },
            {
                "groups": [
                    {
                        "label": "Systems on the same test tickets (all local)",
                        "color": "green",
                        "frac": 3,
                        "cols": 5,
                        "boxes": [
                            ("b1", "baseline_ml", "naive Bayes", "white"),
                            ("b2", "prompt_template", "keyword template", "white"),
                            ("b3", "rag_extractive", "BM25 + hashed rerank", "white"),
                            ("b4", "linear_finetune", "logistic SGD\nnot LoRA", "white"),
                            ("b5", "agents", "unguarded / guarded\ntool policy", "white"),
                        ],
                    },
                    {
                        "label": "Not-run",
                        "color": "gray",
                        "frac": 0.75,
                        "cols": 1,
                        "fill": "white",
                        "dash": "6 5",
                        "boxes": [
                            ("llm", "Hosted model calls", "tokens 0 · price null"),
                            ("lora", "LoRA training", "configs: lora not-run"),
                        ],
                    },
                ]
            },
        ],
        "edges": [
            ("adj", "syn", "approved labels"),
            ("syn", "bench"),
            ("bench", "sys"),
            ("sys", "fail"),
            ("fail", "ref"),
            ("ref", "lfs", "new LFs · row filters", {"dash": "6 5"}),
            ("sys", "@down"),
        ],
    },
    "sketch-iteration": {
        "title": "V1 → V2: change the data, keep the test set",
        "subtitle": "Paired comparison: the same 46 test ids in both iterations. "
        "Retrieval index unchanged (Recall@5 0.9022).",
        "rows": [
            {
                "label": None,
                "chain": True,
                "boxes": [
                    ("v1", "V1", "13 labeling functions\nbaseline_ml accuracy 0.8261\n"
                     "prompt grounded 0.5000\nunguarded agent unsafe 0.0217", "gray"),
                    ("chg", "What changed", "+ lf_db_error_code · lf_pay_error_code\n"
                     "+ lf_auth_on_payments\ntraining-row filter · approved variants\n"
                     "prompt drops glossary appendix", "yellow"),
                    ("v2", "V2", "linear_finetune accuracy 0.8478\n"
                     "prompt grounded 1.0000\nguarded agent unsafe 0.0000", "green"),
                ],
            },
        ],
        "notes": [
            "Latency is perf_counter around each test item from one local run, not a serving SLO. "
            "No model API was called."
        ],
    },
}

if __name__ == "__main__":
    write_all(DIAGRAMS, OUT)
