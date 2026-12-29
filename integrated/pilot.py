"""Local input and portfolio helpers for the five short projects."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORTFOLIO = ROOT / "portfolio"
TOPICS = {
    1: "Weekend liquidity",
    2: "Payment review",
    3: "Evidence retrieval",
    4: "Quantum scheduling",
    5: "Funding and credit risk",
}
LABELS = {
    "capacity": "Reviews per day",
    "baseline_hits": "Issues found by amount",
    "model_hits": "Issues found with both flags",
    "morning_hits": "Issues found with the morning flag",
    "positives": "Confirmed issues in all notices",
    "baseline_supported": "Supported answers from fixed lookup",
    "agent_supported": "Supported answers from the agent",
    "unsafe": "Unsupported agent answers",
    "calls": "Agent tool calls",
    "classical_passes": "Valid days for MIP",
    "gpu_passes": "Valid days for GPU",
    "hybrid_passes": "Valid days for the hybrid method",
    "high_penalty_aed": "Penalty for always booking high",
}


def case(name):
    """Read a fictional bank file shared with the longer projects."""
    with (ROOT / "library" / "resources" / "data" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def result(project):
    path = PORTFOLIO / f"case-{project:02}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def record(project, metrics, note=""):
    """Running code records a result. Only a learner can submit the explanation."""
    title = TOPICS[project]
    previous = result(project)
    saved = previous.get("note", "")
    reviewed = previous.get("reviewed")
    if note.strip():
        saved = note.strip()
        reviewed = metrics
    row = dict(title=title, metrics=metrics, note=saved, reviewed=reviewed)
    payload = json.dumps(row, indent=2, ensure_ascii=False, allow_nan=False)
    PORTFOLIO.mkdir(exist_ok=True)
    (PORTFOLIO / f"case-{project:02}.json").write_text(payload + "\n", encoding="utf-8")
    print(title, "·", state(row))
    write_brief()


def state(row):
    if not row:
        return "Ready to start"
    if not row["note"]:
        return "Result saved · add your decision"
    if row["reviewed"] != row["metrics"]:
        return "Result changed · review your decision"
    return "Decision recorded"


def dashboard():
    for number, title in TOPICS.items():
        print(f"{number}  {title:<24} {state(result(number))}")


def write_brief():
    """Assemble only actual local results. Incomplete work stays visible."""
    lines = ["# Weekend bank · decision brief", "",
             "Fictional exercise. The findings below come from local runs.", ""]
    for number, title in TOPICS.items():
        row = result(number)
        lines.extend([f"## {number} · {title}", "", state(row), ""])
        if not row:
            continue
        lines.extend(["| Measure | Result |", "|---|---:|"])
        for key, value in row["metrics"].items():
            label = LABELS.get(key, key.removesuffix("_aed").replace("_", " ").capitalize())
            if key.endswith("_aed"):
                value = f"AED {value:,.2f}".removesuffix(".00")
            lines.append(f"| {label} | {value} |")
        if row["note"]:
            lines.extend(["", row["note"]])
        lines.append("")
    (PORTFOLIO / "decision-brief.md").write_text("\n".join(lines), encoding="utf-8")
