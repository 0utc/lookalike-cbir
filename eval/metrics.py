"""Pure ranking metrics. `ranked` is a list of product ids, best first."""


def precision_at_k(ranked: list, relevant: set, k: int) -> float:
    """Share of the top-k slots that hold a relevant product (missing slots count as misses)."""
    return sum(i in relevant for i in ranked[:k]) / k


def hit_at_k(ranked: list, target: int, k: int) -> float:
    """1.0 if the target product is in the top-k, else 0.0 (Recall@K for a single target)."""
    return float(target in ranked[:k])


def reciprocal_rank(ranked: list, target: int) -> float:
    """1/rank of the target, 0.0 if absent."""
    for rank, i in enumerate(ranked, start=1):
        if i == target:
            return 1.0 / rank
    return 0.0