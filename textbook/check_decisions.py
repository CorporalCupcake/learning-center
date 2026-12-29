"""Check published prediction exercises."""
import json
import re
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "textbook" / "decisions"
COURSES = {
    "ai": ("ai-machine-learning", 203),
    "bank": ("banking-treasury", 62),
    "crypto": ("blockchain-crypto-stablecoins", 41),
    "pm": ("project-management", 12),
}


def read(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))


def check_case(path, page, item):
    [panel] = re.findall(r'<!-- decision:case -->(.*?)</section>', page, re.S)
    [answer] = re.findall(r'data-reason="([01])"', panel)
    choices = re.findall(r'name="reason" value="[01]"><span>(.*?)</span>', panel)
    assert len(choices) == 2, path
    assert unescape(choices[int(answer)]) == item["interpretation"], path
    assert unescape(choices[1 - int(answer)]) == item["misconception"], path
    assert item["reason"] in unescape(panel) and item["scene"] in unescape(panel), path
    [expected] = re.findall(r"<samp>(.*?)</samp>", panel)
    assert unescape(expected) == {"True": "Yes", "False": "No"}.get(item["result"], item["result"]), path
    assert "<pre" not in panel and not item.get("code"), path
    assert item["result"].strip() and item["result"] == item["result"].strip(), path
    assert item["interpretation"] != item["misconception"], path
    numeric = re.fullmatch(r"[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:e[+-]?[0-9]+)?", item["result"], re.I)
    kind = "number" if numeric else "text"
    assert f'data-kind="{kind}"' in panel, path
    if item["result"].lower() in {"true", "false"}:
        assert "Yes or no?" in panel, path
    if item.get("question"):
        assert item["question"] in unescape(panel), path


def check():
    manual = challenges = 0
    units = read("units")
    for course, (folder, count) in COURSES.items():
        cards = read(course)
        assert len(cards) == count
        outline = (ROOT / "courses" / folder / "index.html").read_text(encoding="utf-8")
        blocks = re.split(r'id="unit-\d+"', outline)[1:]
        assert len(blocks) == len(units[course])
        for number, block in enumerate(blocks, 1):
            unit = units[course][number - 1]
            pattern = (r'data-key="[^"]+" href="([^"]+)"' if course == "ai"
                       else r'<a href="([^"]+)"><small>\d+</small>')
            files = re.findall(pattern, block)
            assert files
            for name in files:
                path = ROOT / "courses" / folder / name
                page = path.read_text(encoding="utf-8")
                for marker in ('class="trace"', 'assets/trace.css', 'assets/trace.js'):
                    assert page.count(marker) == 1, (path, marker)
                assert page.count('class="unit-map"') == int(name == files[0]), path
                assert page.count('class="unit-test"') == int(name == files[-1]), path
                if name == files[0]:
                    assert all(step in unescape(page) for step in unit["route"]), path
                if name == files[-1]:
                    assert unit["challenge"] in unescape(page) and unit["answer"] in unescape(page), path
                    challenges += 1
                check_case(path, page, cards.pop(name))
                manual += 1
        assert not cards, list(cards)
    print(f"Verified {manual} prediction questions with explanations and {challenges} unit challenges.")


if __name__ == "__main__":
    check()
