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


def check():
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
