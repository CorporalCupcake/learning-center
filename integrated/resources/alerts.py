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


def alert_frame(first, last):
    """One row per alert in the synthetic archive, including the eventual audit."""
    import pandas as pd
    return pd.DataFrame(row for batch in batches(first, last) for row in batch)


def flags(rows):
    """The three intake features shared by the frozen model in Workshops 06–08."""
    return rows[["new", "repeat"]].assign(large=rows["amount"].gt(40_000))


def review_mask(rows, scores, slots=6):
    """Choose the top scores per morning. Same tie-break as queue(), using intake IDs."""
    ranked = rows[["day", "id", "amount"]].assign(score=scores)
    if ranked["score"].isna().any() or not ranked["id"].is_unique:
        raise ValueError("Each unique alert needs a score")
    ranked = ranked.sort_values(["day", "score", "amount", "id"],
                                ascending=[True, False, False, True])
    selected = ranked.groupby("day").head(slots)
    return rows["id"].isin(selected["id"])
