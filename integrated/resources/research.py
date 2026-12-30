"""Approved numeric evidence for the two research assistant workshops."""
from pydantic import BaseModel
from pilot import result


# One allowed measure per report. The last column is used only for labelled fixtures.
FIELDS = {
    5: ("pending_audits", "Pending payment audits on day 60", "alerts", 165),
    6: ("model_hits", "Issues found by the learned payment queue on test mornings", "issues", 55),
    8: ("gain", "Extra issues from the shadow queue on the holdout", "issues", 15),
    12: ("slowest_minutes", "Slowest assisted review including referral", "minutes", 19),
    16: ("hybrid_passes", "Hybrid quantum scheduler valid days in four benchmark days", "days", 2),
    19: ("peak_lots", "Worst euro funding shortage before backup in the replay", "lots", 4),
    20: ("observed_net_aed", "Estimated net saving in the simulated committee brief", "AED", 130),
}


class Finding(BaseModel, extra="forbid", strict=True):
    source: str
    value: int
    unit: str


def citation(card):
    return {key: card[key] for key in ("source", "value", "unit")}


def load_cards(*, fixtures=False):
    """No notes, model-selected paths, or fallback values for partial portfolios."""
    cards = {}
    for number, (key, topic, unit, example) in FIELDS.items():
        origin, value = "example fixture", example
        if not fixtures:
            try:
                row = result(number)
            except (ValueError, OSError):
                continue
            if not isinstance(row, dict) or row.get("number") != number:
                continue
            metrics = row.get("metrics")
            if not isinstance(metrics, dict) or row.get("reviewed") not in (None, metrics):
                continue
            value = metrics.get(key)
            if type(value) is not int:
                continue
            origin = "local exercise" if row.get("reviewed") is None else "locally reviewed exercise"
        cards[number] = dict(source=f"W{number:02}.{key}", topic=topic, value=value,
                             unit=unit, origin=origin)
    return cards
