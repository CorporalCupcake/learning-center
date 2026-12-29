"""Reproduce the synthetic teaching case with Python 3.9+ and the standard library."""
import csv
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def paired_cases():
    cases, times = {}, {}
    for row in rows("corrections.csv"):
        key = row["case_id"]
        check(key not in times, f"Duplicate repair key {key}")
        times[key] = int(row["repair_min"])
        check(times[key] >= 0, f"Negative time for {key}")
    repeats = []
    for row in rows("raw.csv"):
        key = row["case_id"]
        if key in cases:
            check(key == "R04" and cases[key] == row, f"Investigate duplicate {key}")
            repeats.append(key)
        else:
            cases[key] = row
    check(repeats == ["R04"], "Input differs from the documented export")
    check(set(cases) == set(times) == {f"R{i:02}" for i in range(1, 13)}, "Unmatched IDs")
    for key, row in cases.items():
        if row["repair_min"] != "":
            check(int(row["repair_min"]) == times[key], f"Conflicting time for {key}")
        row["repair_min"] = times[key]
        for column in ("template_min", "assisted_min", "template_false", "assisted_false"):
            row[column] = int(row[column])
            check(row[column] >= 0, f"Negative value for {key}")
        for flag in ("template_false", "assisted_false"):
            check(row[flag] in (0, 1), f"Invalid binary flag for {key}")
        check(row["template_false"] == 0, "This design has no template repair field")
        check(bool(row["assisted_false"]) == bool(times[key]), f"Check repair for {key}")
    return list(cases.values())


def main():
    cases = paired_cases()
    differences = [r["template_min"] - r["assisted_min"] for r in cases]
    print(f"First-review minutes saved per pair, mean {mean(differences):g}, SD {stdev(differences):g}")
    table = [["workflow", "cases", "initial_min", "repair_min", "total_min", "false_confirmations"]]
    for method in ("template", "assisted"):
        initial = sum(r[method + "_min"] for r in cases)
        errors = sum(r[method + "_false"] for r in cases)
        repairs = sum(r["repair_min"] for r in cases) if method == "assisted" else 0
        table.append([method, len(cases), initial, repairs, initial + repairs, errors])
    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(table)
    for row in table:
        print(*row, sep=" | ")


if __name__ == "__main__":
    main()
