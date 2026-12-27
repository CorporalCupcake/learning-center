#!/usr/bin/env python3
"""Build index.html from Curriculum.md and the lecture files in lectures/.

Run after adding or renaming a lecture:  python3 build.py

A lecture is linked from the index when a file named
lectures/block-N/N-MM-anything.html exists (e.g. block-1/1-02-prevention-paradox.html).
Standard library only.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CURRICULUM = ROOT / "Curriculum.md"
LECTURES = ROOT / "lectures"
OUT = ROOT / "index.html"

BLOCK_RE = re.compile(r"^## Block (\d+) — (.+?) \(weeks (\d+)–(\d+)\)\s*$")
LECTURE_RE = re.compile(r"^\| (\d+)\.(\d+) \| (.+?) \| (Recognise|Use|Master) \|\s*$")
PROJECT_RE = re.compile(r"^\*\*Project (\w+): (.+?)\*\* (.+)$")


def inline_md(text: str) -> str:
    """Minimal Markdown → HTML for bold/italic, after escaping."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"(https?://[^\s<]+[^\s<.,;)])", r'<a href="\1">\1</a>', text)
    return text


def parse_curriculum() -> list[dict]:
    blocks: list[dict] = []
    current = None
    in_papers = False
    for line in CURRICULUM.read_text(encoding="utf-8").splitlines():
        m = BLOCK_RE.match(line)
        if m:
            current = {
                "n": int(m[1]),
                "title": m[2],
                "weeks": (int(m[3]), int(m[4])),
                "lectures": [],
                "intro": "",
                "projects": [],
                "papers": [],
            }
            in_papers = False
            blocks.append(current)
            continue
        if line.startswith("## ") and current is not None and not BLOCK_RE.match(line):
            current = None  # left the block sections (e.g. "## Project rules")
            continue
        if current is None:
            continue
        if not current["intro"] and line.strip() and not line.startswith(("|", "#", "**")):
            current["intro"] = line.strip()
            continue
        if line.strip() == "**Papers to read:**":
            in_papers = True
            continue
        if in_papers:
            if line.startswith("- "):
                current["papers"].append(line[2:].strip())
                continue
            in_papers = False
        m = LECTURE_RE.match(line)
        if m:
            current["lectures"].append(
                {"block": int(m[1]), "num": int(m[2]), "title": m[3], "tier": m[4]}
            )
            continue
        m = PROJECT_RE.match(line)
        if m:
            current["projects"].append({"id": m[1], "title": m[2], "desc": m[3]})
    return blocks


def find_lecture_files() -> dict[tuple[int, int], Path]:
    found = {}
    for path in LECTURES.glob("block-*/*.html"):
        m = re.match(r"^(\d+)-(\d+)-", path.name)
        if m:
            key = (int(m[1]), int(m[2]))
            if key in found or path.parent.name != f"block-{key[0]}":
                raise ValueError(f"Duplicate or misplaced lecture {key}: {path}")
            found[key] = path.relative_to(ROOT)
    return found


def render(blocks: list[dict], files: dict) -> str:
    total = sum(len(b["lectures"]) for b in blocks)
    ready_total = sum(1 for b in blocks for l in b["lectures"] if (l["block"], l["num"]) in files)

    open_block = blocks[0]["n"]
    first = files.get((open_block, blocks[0]["lectures"][0]["num"]))
    start = f'<a href="{first.as_posix()}">Start with Lecture 1.1</a>' if first else "Begin in Block 1"
    diagnostics = sum((b["n"], 0) in files for b in blocks)
    extra_label = f" + {diagnostics} diagnostic{'s' if diagnostics != 1 else ''}" if diagnostics else ""

    parts = []
    for b in blocks:
        n_ready = sum(1 for l in b["lectures"] if (l["block"], l["num"]) in files)
        n = len(b["lectures"])
        items = []
        # Optional opener not in the lecture table, e.g. lectures/block-3/3-00-diagnostic.html (listed as N.0).
        extra = files.get((b["n"], 0))
        if extra:
            t = re.search(r"<title>(?:\d+\.\d+\s+)?(.*?)(?: · .*)?</title>", (ROOT / extra).read_text(encoding="utf-8"), re.S)
            title = html.escape(html.unescape(t[1].strip())) if t else "Diagnostic"
            items.append(
                f'<li class="lec-ready" data-id="{b["n"]}.0"><span class="lec-num">{b["n"]}.0</span>'
                f'<span class="lec-title"><a href="{extra.as_posix()}">{title}</a></span>'
                f'<button type="button" class="done-toggle" aria-pressed="false" aria-label="Mark done: {b["n"]}.0"></button></li>'
            )
        for l in b["lectures"]:
            key = (l["block"], l["num"])
            title = html.escape(l["title"])
            if key in files:
                href = files[key].as_posix()
                items.append(
                    f'<li class="lec-ready" data-id="{l["block"]}.{l["num"]}"><span class="lec-num">{l["block"]}.{l["num"]}</span>'
                    f'<span class="lec-title"><a href="{href}">{title}</a></span>'
                    f'<button type="button" class="done-toggle" aria-pressed="false" aria-label="Mark done: {l["block"]}.{l["num"]}"></button></li>'
                )
            else:
                items.append(
                    f'<li class="lec-pending"><span class="lec-num">{l["block"]}.{l["num"]}</span>'
                    f'<span class="lec-title">{title}</span></li>'
                )
        projects = "".join(
            f'<div class="project"><p><strong>Project {p["id"]}: {inline_md(p["title"])}</strong> '
            f'{inline_md(p["desc"])}</p></div>'
            for p in b["projects"]
        )
        papers = ""
        if b["papers"]:
            lis = "".join(f"<li>{inline_md(p)}</li>" for p in b["papers"])
            papers = f'<div class="papers"><p class="papers-title">Papers to read this block</p><ul>{lis}</ul></div>'
        is_open = " open" if b["n"] == open_block else ""
        parts.append(
            f"""<details class="block" id="block-{b['n']}"{is_open}>
  <summary>
    <span class="block-title">Block {b['n']} · {html.escape(b['title'])}</span>
    <span class="block-weeks">Weeks {b['weeks'][0]}–{b['weeks'][1]}</span>
    <span class="block-progress">{n_ready} of {n} lectures{" + diagnostic" if extra else ""}<span class="block-done"></span></span>
    <span class="progress-bar" title="Share of activities marked done"><span style="width:0%"></span></span>
  </summary>
  <div class="block-body">
    <p>{inline_md(b["intro"])}</p>
    <ol class="lecture-list">
      {''.join(items)}
    </ol>
    {projects}
    {papers}
  </div>
</details>"""
        )

    blocks_html = "\n".join(parts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>Public Health &amp; Epidemiology Curriculum</title>
  <link rel="stylesheet" href="assets/css/style.css">
  <script defer src="assets/js/progress.js"></script>
</head>
<body>
<!-- Generated by build.py from Curriculum.md. Do not edit by hand. -->
<script src="../assets/courses.js" data-course="public-health-epidemiology"></script>
<main>
  <h1>Public Health &amp; Epidemiology</h1>
  <p class="lede">A bakery changes one recipe. How could you tell whether it improved a town’s health, who benefited and what the change cost?</p>
  <p>{start}. Follow the examples from counting events to testing policies, evaluating health AI and defending a research proposal. Try the questions before opening each answer.</p>
  <p>Teaching cases use fictional numbers unless a source is identified. Progress includes the Block 3 diagnostic. Each block also includes a project and readings.</p>

  <div class="legend">
    <span><strong>{ready_total}</strong> of {total} lectures{extra_label}</span>
    <span class="overall-done"></span>
  </div>

  {blocks_html}

  <p style="margin-top:2rem"><a href="Curriculum.md">Full curriculum document (project rules, data, journals, textbooks)</a></p>
</main>
</body>
</html>
"""


def main() -> None:
    blocks = parse_curriculum()
    if not blocks:
        raise SystemExit("No blocks found in Curriculum.md — check the '## Block N — … (weeks a–b)' headings.")
    files = find_lecture_files()
    OUT.write_text(render(blocks, files), encoding="utf-8")
    n_lec = sum(len(b["lectures"]) for b in blocks)
    written = sum((l["block"], l["num"]) in files for b in blocks for l in b["lectures"])
    print(f"Wrote {OUT.name}: {len(blocks)} blocks, {written}/{n_lec} lectures, additional activities: {len(files)-written}.")


if __name__ == "__main__":
    main()
