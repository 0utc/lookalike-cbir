from eval.judge_queries import build_pool, load_judgements, save_judgements, summarise


def test_pool_merges_models_and_shared_images():
    rankings = {"mobilenet_v2": [1, 2], "dinov2_small": [2, 3]}
    pool = build_pool("qA01", rankings, {1: "a.jpg", 2: "b.jpg", 3: "a.jpg"})
    assert sorted((img, sorted(ids)) for img, ids in pool) == [("a.jpg", [1, 3]), ("b.jpg", [2])]


def test_judgements_round_trip(tmp_path):
    path = tmp_path / "j.csv"
    save_judgements({"qA01": {2: False, 1: True}}, path)
    assert load_judgements(path) == {"qA01": {1: True, 2: False}}


def test_summary_counts_only_fully_judged_queries():
    rankings = {
        "qA01": {"mobilenet_v2": [1, 2], "dinov2_small": [2, 1]},
        "qB01": {"mobilenet_v2": [3, 4], "dinov2_small": [3, 4]},
    }
    out = summarise(rankings, {"qA01": {1: True, 2: False}, "qB01": {3: True}}, k=2)
    assert out["judged"] == 1 and "B" not in out["models"]["mobilenet_v2"]
    assert out["models"]["mobilenet_v2"]["all"]["P@1"] == 1.0
    assert out["models"]["dinov2_small"]["all"]["P@1"] == 0.0
    assert out["models"]["dinov2_small"]["all"]["P@2"] == 0.5
