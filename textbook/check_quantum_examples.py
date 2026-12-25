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


FOUNDATIONS = {
    "system.html": ("physical system", "state", "preparation", "measurement", "outcome"),
    "probability.html": ("probability", "relative frequency", "conditional probability"),
    "state.html": ("amplitude", "Born rule", "position wavefunction", "probability density"),
    "basis.html": ("qubit", "basis", "eigenstate", "expectation value"),
    "superposition.html": ("superposition", "relative phase", "interference", "mixed state"),
    "evolution.html": ("Hamiltonian", "Schrödinger equation", "quantum gate"),
    "repeat.html": ("projective measurement", "postselection"),
}


def check_definition(page, text):
    """Unit 1 is direct reading. Interactive exercises start in Unit 2."""
    terms = {word.casefold() for word in re.findall(r"<strong>(.*?)</strong>", text)}
    for term in FOUNDATIONS[page]:
        assert term.casefold() in terms, (page, term)
    article = text.split("<article>", 1)[1].split("</article>", 1)[0]
    assert not re.search(r"<(?:form|pre|code|script|table|details|button)\b", article), page
    assert not re.search(r'class="(?:challenge|lab|trace|example|six-runs)"', article), page


def check():
    outline = (COURSE / "index.html").read_text()
    units = re.findall(r'<section id="unit-\d+">(.*?)</section>', outline, re.S)
    run("quantum_lab.py")
    count = 0
    solutions = 0
    for number, unit in enumerate(units, 1):
        pages = re.findall(r'<a href="(.*?)"><small>\d+</small>', unit)
        assert pages
        if number == 1:
            assert pages == list(FOUNDATIONS)
        for page in pages:
            text = (COURSE / page).read_text()
            title = re.search(r"<h1>(.*?)</h1>", text)[1]
            label = title + (' · Lab' if 'class="lab"' in text else '')
            assert f"</small>{label}</a>" in unit, page
            if number == 1:
                check_definition(page, text)
                continue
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
    assert len(units) == 12 and count + len(FOUNDATIONS) == 85
    print(f"Checked {len(FOUNDATIONS)} concept lessons, the simulator, {count} predictions and {solutions} worked programs across {len(units)} units.")


if __name__ == "__main__":
    check()
