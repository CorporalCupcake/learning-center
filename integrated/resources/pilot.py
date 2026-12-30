"""Portable workshop records. All learner data stays beside the course."""
import csv
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PORTFOLIO = TOOLS.parent / "portfolio" / "workshops"
PROJECTS = json.loads((TOOLS / "workshops.json").read_text(encoding="utf-8"))
SESSIONS = {int(slug[:2]): title for project in PROJECTS for slug, title, _ in project["workshops"]}
PROJECT_FOR = {int(slug[:2]): project for project in PROJECTS for slug, *_ in project["workshops"]}
CHECKS = {
    3: ("feed_checked", "Catch the broken quotes"),
    4: ("model_checked", "Fit the curve and refer outside strikes"),
    6: ("independent_fit_checked", "Fit and test your own forest"),
    9: ("scope_checked", "Check retrieval by role and date"),
    11: ("routing_passed", "Check the tool route"),
    12: ("rule_checked", "Finish the release rule"),
    13: ("circuit_checks", "Repair the readout, angle and phase tests"),
    14: ("circuit_checks", "Check both wires and the revised search rule"),
    15: ("repricing_checked", "Repair the Qiskit quote"),
    16: ("acceptance_checked", "Finish the acceptance test"),
    17: ("revised_quote_checked", "Check the revised daily price"),
    18: ("learner_policy", "Specify your policy"),
    19: ("rule_checked", "Test your recommendation rule"),
    20: ("committee_ready", "Finish your independent brief"),
    21: ("grounding_checked", "Verify the retrieved citation"),
    22: ("dispatch_checked", "Test the tool request and verdict"),
    23: ("transfer_checked", "Check the second strike"),
    24: ("sampler_checked", "Test the payout wire"),
    25: ("receipt_checked", "Match the final event to the ticket"),
    26: ("ladder_checked", "Carry overdue redemptions forward"),
    27: ("depth_checked", "Check executable size and partial sales"),
    28: ("reconciliation_checked", "Check missing and conflicting credits"),
}


def case(name):
    with (TOOLS / "data" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def result(number):
    path = PORTFOLIO / f"workshop-{number:02}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def first_replay(policy, start):
    """Keep the first policy evaluated on this period, even after edits."""
    PORTFOLIO.mkdir(exist_ok=True, parents=True)
    log = PORTFOLIO / f"first-replay-{start}.json"
    if not log.exists():
        log.write_text(json.dumps(policy, indent=2) + "\n", encoding="utf-8")
    return json.loads(log.read_text(encoding="utf-8"))


def state(row):
    if not row:
        return "Ready to start"
    if row["number"] == 19 and not row["metrics"].get("freshness_checked"):
        return "Check the file date and fallback"
    if row["number"] == 21 and not row["metrics"].get("retrieval_checked"):
        return "Reject irrelevant evidence"
    check = CHECKS.get(row["number"])
    if check and not row["metrics"].get(check[0]):
        return check[1]
    if not row["note"]:
        return "Add your decision"
    if row["reviewed"] != row["metrics"]:
        return "Results changed · revisit your decision"
    return "Decision recorded"


def dashboard():
    pending = []
    for index, project in enumerate(PROJECTS, 1):
        if project.get("mode") == "reading":
            print(f"{index}  {project['title']:<36} Reading · self-checks")
            continue
        numbers = [int(s[0][:2]) for s in project["workshops"]]
        open_items = [n for n in numbers if state(result(n)) != "Decision recorded"]
        pending.extend(open_items)
        print(f"{index}  {project['title']:<36} {len(numbers)-len(open_items)}/{len(numbers)}")
    if pending:
        n = pending[0]
        print(f"\nNext · {n:02} {SESSIONS[n]} · {state(result(n))}")
    else:
        print("\nAll hands-on decisions recorded. Try transferring the plan to a different desk.")


def display_metric(key, value):
    currency = key.split("_")[-1]
    if currency not in ("aed", "eur", "usd", "sar"):
        currency = ""
    label = key.removesuffix("_" + currency).replace("_", " ").capitalize()
    label = label.replace("r2", "R²").replace("p value", "p-value")
    for short in ("gpu", "mip", "mae", "rmse", "auc", "pd", "lgd", "ead"):
        label = " ".join(short.upper() if word.lower() == short else word for word in label.split())
    if isinstance(value, bool):
        value = "Yes" if value else "No"
    elif isinstance(value, (float, int)):
        if currency == "usd":
            value = f"USD {value:,.6f}".rstrip("0").rstrip(".")
        elif currency:
            value = f"{currency.upper()} {value:,.2f}".removesuffix(".00")
        else:
            value = f"{value:,.4f}".rstrip("0").rstrip(".")
    return f"| {label} | {value} |"


def record(number, metrics, note=""):
    """Only an authored note can record a decision. A blank rerun never erases one."""
    previous = result(number)
    saved, reviewed = previous.get("note", ""), previous.get("reviewed")
    if note.strip() and note.strip() != saved:
        saved, reviewed = note.strip(), metrics
    row = dict(number=number, title=SESSIONS[number], metrics=metrics, note=saved, reviewed=reviewed)
    text = json.dumps(row, indent=2, ensure_ascii=False, allow_nan=False)
    PORTFOLIO.mkdir(exist_ok=True, parents=True)
    (PORTFOLIO / f"workshop-{number:02}.json").write_text(text + "\n", encoding="utf-8")
    project = PROJECT_FOR[number]
    context = ("Training exercise using historical TSLA quotes from the Cboe DataShop sample."
               if number in (3, 4, 23, 24) else "Fictional training case.")
    lines = ["# " + project["output"], "", project["decision"], "", context, ""]
    for slug, title, _ in project["workshops"]:
        item = result(int(slug[:2]))
        lines.extend([f"## {slug[:2]} · {title}", "", state(item), ""])
        if item:
            if item["note"]:
                lines.extend([item["note"], ""])
            lines.extend(["| Measure | Result |", "|---|---:|"])
            lines.extend(display_metric(k, v) for k, v in item["metrics"].items())
            lines.append("")
    report = PORTFOLIO / (project["folder"] + ".md")
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"{number:02} · {state(row)} · portfolio/workshops/{report.name}")
