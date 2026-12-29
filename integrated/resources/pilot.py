"""Portable workshop records. All learner data stays beside the course."""
import csv
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
PORTFOLIO = TOOLS.parent / "portfolio" / "workshops"
PROJECTS = json.loads((TOOLS / "workshops.json").read_text(encoding="utf-8"))
SESSIONS = {int(slug[:2]): title for project in PROJECTS for slug, title, _ in project["workshops"]}
CHECKS = {
    12: ("rule_checked", "Finish the release rule"),
    16: ("acceptance_checked", "Finish the acceptance test"),
    18: ("learner_policy", "Specify your policy"),
    19: ("rule_checked", "Test your recommendation rule"),
    20: ("committee_ready", "Finish your independent brief"),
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
        print(f"{index}  {project['title']:<36} {4-len(open_items)}/4")
    if pending:
        n = pending[0]
        print(f"\nNext · {n:02} {SESSIONS[n]} · {state(result(n))}")
    else:
        print("\nAll hands-on decisions recorded. Try transferring the plan to a different desk.")


def display_metric(key, value):
    label = key.removesuffix("_aed").removesuffix("_eur").replace("_", " ").capitalize()
    label = label.replace("r2", "R²").replace("p value", "p-value")
    for short in ("gpu", "mip", "mae", "rmse", "auc", "pd", "lgd", "ead"):
        label = " ".join(short.upper() if word.lower() == short else word for word in label.split())
    if isinstance(value, bool):
        value = "Yes" if value else "No"
    elif isinstance(value, (float, int)):
        if key.endswith(("_aed", "_eur")):
            value = f"{key[-3:].upper()} {value:,.2f}".removesuffix(".00")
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
    project = PROJECTS[(number-1)//4]
    lines = ["# " + project["output"], "", project["decision"], "", "Fictional training case.", ""]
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
