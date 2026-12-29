"""Fictional EUR nostro observations. Amounts are lots of EUR 10,000."""
from random import Random

def ledger(first, last):
    """One independent booking day per row. The final period includes a feed change."""
    rows = []
    for day in range(first, last + 1):
        rng = Random(2100 + day)
        scheduled = rng.randint(5, 14)
        late = rng.random() < 0.25
        flag = "warning" if late else "quiet"
        if rng.random() < (0.18 if day > 100 else 0.04):
            flag = "quiet" if late else "warning"
        if rng.random() < 0.08:
            flag = "missing"
        residual = rng.choice([3, 4, 4, 5]) if late else rng.choice([-2, -1, 0, 0, 0, 1])
        rows.append(dict(day=day, scheduled=scheduled, signal=flag, actual=scheduled+residual))
    return rows


def compare(rows, policy, premium=50, overhead=6):
    """Matched incremental cost in AED. A positive difference favours the proposal."""
    results = []
    for row in rows:
        flag = row["signal"]
        booked = row["scheduled"] + policy[flag]
        short = max(row["actual"] - booked, 0)
        def penalty(reserve):
            gap = row["actual"] - reserve
            return 10 * max(-gap, 0) + premium * max(gap, 0)
        base = penalty(row["scheduled"] + 3)
        total = penalty(booked) + overhead
        results.append(dict(day=row["day"], signal=flag, booked=booked, short=short,
                            baseline=base, cost=total, gain=base-total))
    return results
