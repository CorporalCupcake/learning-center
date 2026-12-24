"""Check published prediction exercises. Only run on trusted course source."""
import json
import re
import subprocess
import sys
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "textbook" / "decisions"
COURSES = {
    "ai": ("ai-machine-learning", 203),
    "bank": ("banking-treasury", 62),
    "crypto": ("blockchain-crypto-stablecoins", 41),
    "pm": ("project-management", 36),
}


def read(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))


def check_case(path, page, item, on_paper):
    [panel] = re.findall(r'<!-- decision:case -->(.*?)</section>', page, re.S)
    [answer] = re.findall(r'data-reason="([01])"', panel)
    choices = re.findall(r'name="reason" value="[01]"><span>(.*?)</span>', panel)
    assert len(choices) == 2, path
    assert unescape(choices[int(answer)]) == item["interpretation"], path
    assert unescape(choices[1 - int(answer)]) == item["misconception"], path
    assert item["reason"] in unescape(panel) and item["scene"] in unescape(panel), path
    [expected] = re.findall(r"<samp>(.*?)</samp>", panel)
    assert unescape(expected) == item["result"], path
    samples = re.findall(r'<code class="language-python">(.*?)</code>', panel, re.S)
    if on_paper:
        assert not samples and not item["code"], path
        float(item["result"])
        return
    assert [unescape(s) for s in samples] == [item["code"]], path
    actual = subprocess.run(
        [sys.executable, "-I", "-S", "-c", item["code"]],
        check=True, capture_output=True, timeout=5, text=True
    ).stdout.strip()
    assert actual == item["result"], (path, actual, item["result"])


def check():
    manual = snippets = challenges = 0
    units = read("units")
    for course, (folder, count) in COURSES.items():
        cards = read(course)
        assert len(cards) == count
        outline = (ROOT / folder / "index.html").read_text(encoding="utf-8")
        blocks = re.split(r'id="unit-\d+"', outline)[1:]
        assert len(blocks) == len(units[course])
        for number, block in enumerate(blocks, 1):
            unit = units[course][number - 1]
            pattern = (r'data-key="[^"]+" href="([^"]+)"' if course == "ai"
                       else r'<a href="([^"]+)"><small>\d+</small>')
            files = re.findall(pattern, block)
            assert files
            for name in files:
                path = ROOT / folder / name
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
                on_paper = course == "ai" and number <= 2
                check_case(path, page, cards.pop(name), on_paper)
                manual += on_paper
                snippets += not on_paper
        assert not cards, list(cards)
    print(f"Verified {snippets} Python outputs, {manual} hand-exercise placements and {challenges} unit challenges.")


if __name__ == "__main__":
    check()
