from eval.metrics import hit_at_k, precision_at_k, reciprocal_rank


def test_precision_at_k():
    assert precision_at_k([1, 2, 3, 4], {1, 3}, 4) == 0.5
    assert precision_at_k([1], {1}, 5) == 0.2  # missing slots count as misses


def test_hit_at_k():
    assert hit_at_k([5, 6, 7], 6, 1) == 0.0
    assert hit_at_k([5, 6, 7], 6, 2) == 1.0


def test_reciprocal_rank():
    assert reciprocal_rank([5, 6, 7], 7) == 1 / 3
    assert reciprocal_rank([5, 6, 7], 9) == 0.0