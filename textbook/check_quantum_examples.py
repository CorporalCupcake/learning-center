"""Run the trusted Python lesson examples and compare them with the published key."""

from html import unescape
from pathlib import Path
import re
import subprocess
import sys

COURSE = Path(__file__).resolve().parents[1] / "quantum-computing"


def run(*args):
    return subprocess.run(
        [sys.executable, "-B", *args], cwd=COURSE, check=True,
        capture_output=True, text=True, timeout=10
    ).stdout.strip()


def check_opening_runs():
    """The second lesson groups the first lesson's record without resampling."""
    first, second = [(COURSE / name).read_text() for name in ("system.html", "probability.html")]

    def record(page):
        table = page.split('<table class="six-runs">', 1)[1].split('</table>', 1)[0]
        return re.findall(r'<td>([LR])</td>', table)

    runs = record(first)
    assert len(runs) == 6 and record(second) == runs
    pairs = [a + b for a, b in zip(runs[::2], runs[1::2])]
    strip = second.split('<p class="pair-strip">', 1)[1].split('</p>', 1)[0]
    assert pairs == [a + b for a, b in re.findall(r'>([LR]) ([LR])<', strip)]
    assert pairs[1] == "RR", "Lessons 2 and 3 revisit runs 3 and 4"
    for page, counts in [
        (first, dict(runs=len(runs), right=runs.count("R"))),
        (second, dict(pairs=len(pairs), first_right=runs[::2].count("R"), both_right=pairs.count("RR"))),
    ]:
        for key, value in counts.items():
            assert re.search(rf'\b{key} = {value}\b', page), (key, value)


def check():
    check_opening_runs()
    outline = (COURSE / "index.html").read_text()
    units = re.findall(r'<section id="unit-\d+">(.*?)</section>', outline, re.S)
    run("quantum_lab.py")
    count = 0
    solutions = 0
    for unit in units:
        pages = re.findall(r'<a href="(.*?)"><small>\d+</small>', unit)
        assert pages
        for page in pages:
            text = (COURSE / page).read_text()
            [(sample, expected)] = re.findall(
                r'<code class="language-python">(.*?)</code>.*?<samp>(.*?)</samp>',
                text, re.S
            )
            actual = run("-c", unescape(sample))
            assert actual == unescape(expected), (page, actual, expected)
            assert text.count('name="reason"') == 3, page
            assert re.search(r'data-reason="[012]"', text), page
            assert text.count('class="challenge"') == int(page == pages[-1]), page
            for solution in re.findall(r'aria-label="Python solution"><code>(.*?)</code>', text, re.S):
                run("-c", unescape(solution))
                solutions += 1
            count += 1
    assert len(units) == 12 and count == 85
    print(f"Checked the simulator, {count} predictions and {solutions} worked programs across {len(units)} units.")


if __name__ == "__main__":
    check()
