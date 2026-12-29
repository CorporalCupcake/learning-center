"""Synthetic morning alerts for workshops 05–08. No bank connections."""
from random import Random
from statistics import mean


def batches(first, last):
    """Yield whole mornings. The independent audit closes within seven days."""
    for day in range(first, last + 1):
        rng = Random(7000 + day)
        batch = []
        for i in range(40):
            small = rng.random() < 0.35
            amount = rng.randint(100, 20000 if small else 50000)
            new = rng.random() < 0.30
            repeat = rng.random() < (0.55 if small and day >= 131 else 0.18)
            # A feed change makes repeat common and uninformative for small firms.
            signal = repeat and not (small and day >= 131)
            chance = 0.025 + 0.12 * new + 0.32 * signal + 0.05 * (amount > 40000)
            batch.append(dict(id=day * 100 + i, day=day, amount=amount,
                              segment="small" if small else "other", new=new,
                              repeat=repeat, issue=int(rng.random() < chance),
                              closed=day + rng.randint(1, 7)))
        yield batch


def queue(batch, score, limit=6):
    """Score only morning fields. Break ties by amount, then arrival order."""
    visible = [{k: row[k] for k in ("id", "amount", "new", "repeat", "segment")}
               for row in batch]
    ranked = sorted(visible, key=lambda r: (score(r), r["amount"]), reverse=True)
    return [r["id"] for r in ranked[:limit]]


def hits(batch, ids):
    return sum(r["issue"] for r in batch if r["id"] in ids)


def interval(differences):
    """Central 95% percentile interval by resampling independent units."""
    rng = Random(99)
    samples = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(1000))
    return round(samples[25], 2), round(samples[974], 2)


# Keep the first two questions fixed. Within each leaf split by the middle amount.
def _amount_branch(rows, minimum):
    ordered = sorted(r["amount"] for r in rows)
    if len(rows) < 2 * minimum:
        return mean(r["issue"] for r in rows)
    cut = ordered[len(rows) // 2 - 1]
    lower = [r for r in rows if r["amount"] <= cut]
    upper = [r for r in rows if r["amount"] > cut]
    if min(len(lower), len(upper)) < minimum:
        return mean(r["issue"] for r in rows)
    return cut, _amount_branch(lower, minimum), _amount_branch(upper, minimum)


def with_amounts(rows, minimum):
    """Refine the four repeat/payee groups with median amount splits for Workshop 06."""
    if type(minimum) is not int or minimum < 1:
        raise ValueError("Choose at least one alert per leaf")

    branches = {}
    for key in [(False, False), (False, True), (True, False), (True, True)]:
        group = [r for r in rows if (r["repeat"], r["new"]) == key]
        branches[key] = _amount_branch(group, minimum) if group else mean(r["issue"] for r in rows)

    def score(r):
        node = branches[r["repeat"], r["new"]]
        while isinstance(node, tuple):
            cut, lower, upper = node
            node = lower if r["amount"] <= cut else upper
        return node
    return score
