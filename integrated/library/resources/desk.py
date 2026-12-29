"""Local notebook plumbing. No decisions, fitting or simulation live here."""
import csv
from html import escape
import json
from pathlib import Path
import re

from IPython.display import HTML, Markdown, display

RESOURCES = Path(__file__).resolve().parent
ROOT = RESOURCES.parent
PROJECTS = json.loads((RESOURCES / "projects.json").read_text())
PORTFOLIO = ROOT / "portfolio"


def rows(name):
    """Read an immutable case as text so the caller decides units and types."""
    with (RESOURCES / "data" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def publish(project, metrics, decision):
    """Overwrite only the reproducible results, keeping personal notes separate."""
    PORTFOLIO.mkdir(exist_ok=True)
    record = dict(project=project, metrics=metrics, recommendation=decision)
    path = PORTFOLIO / f"{project:02}.json"
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    display(Markdown(f"**{PROJECTS[project-1][3]}** · `portfolio/{path.name}`\n\n{decision}"))


def evidence(project):
    """Return a local result or the packaged demonstration, with visible provenance."""
    path = PORTFOLIO / f"{project:02}.json"
    if not path.is_file():
        slug = PROJECTS[project-1][0]
        path = RESOURCES / "examples" / f"{project:02}-{slug}.json"
    record = json.loads(path.read_text())
    if record["project"] != project:
        raise ValueError(f"Unexpected project in {path}")
    return path.relative_to(ROOT).as_posix(), record


def dashboard(current=None):
    """Read progress from one learner-written note per milestone."""
    def note(i, j):
        path = PORTFOLIO / f"{i}.{j}.txt"
        return path.is_file() and bool(path.read_text().strip())

    lines = []
    completed = 0
    next_step = None
    for i, (_, title, requires, deliverable, stages) in enumerate(PROJECTS, 1):
        done = [note(i, j) for j in range(1, 4)]
        result = (PORTFOLIO / f"{i:02}.json").exists()
        ready = all(done) and result
        completed += ready
        if next_step is None and not ready:
            next_step = f"{i}.{done.index(False)+1}" if not all(done) else f"{i} · export"
        if current is not None and current != i:
            continue
        deps = ", ".join(map(str, requires)) or "Start here"
        lines.append(f"**{i} · {title}**  \nPrior projects · {deps}  \n"
                     f"{'Exported' if result else 'To produce'} · {deliverable}\n")
        for j, skill in enumerate(stages, 1):
            lines.append(f"- {'Demonstrated' if done[j-1] else 'Ahead'} · {i}.{j} {skill}")
        lines.append("")
    display(Markdown(f"**{completed} of 8 projects demonstrated** · "
                     f"Next milestone · {next_step or 'Portfolio review'}\n\n" + "\n".join(lines)))


def checkpoint(stage, note=""):
    """Save only explicit learner evidence. A blank rerun leaves existing notes intact."""
    if not re.fullmatch(r"[1-8]\.[1-3]", stage):
        raise ValueError("Use a stage such as 1.2")
    if note.strip():
        PORTFOLIO.mkdir(exist_ok=True)
        (PORTFOLIO / f"{stage}.txt").write_text(note.strip() + "\n")
    dashboard(int(stage[0]))


def lab(key):
    """Run a bundled, isolated teaching control without a server or an external site."""
    if not re.fullmatch(r"[ABQ][0-9]{3}", key):
        raise ValueError("Expected a case identifier")
    page = (RESOURCES / "labs" / f"{key}.html").read_text()
    display(HTML(f'<div><iframe title="Experiment {key}" sandbox="allow-scripts" '
                 f'style="border:1px solid #9996;width:99%;height:510px" '
                 f'srcdoc="{escape(page, quote=True)}"></iframe></div>'))
