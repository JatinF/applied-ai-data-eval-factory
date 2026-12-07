from data_eval_factory.coding_eval import run


def test_coding_eval_does_not_touch_ticket_f1() -> None:
    report = run()
    assert report["n"] == 2
    assert report["patch_correctness"] == 1.0
    assert report["hosted_llm_judge"] == "not-run"
    assert report["local_judge_accuracy"] == 1.0
    assert report["overconfident_judge_accuracy"] == 0.5
