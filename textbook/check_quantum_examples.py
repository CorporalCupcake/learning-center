"""Check the quantum learning sequence and run the published program predictions."""

import argparse
from html import unescape
from importlib.util import find_spec
from pathlib import Path
import re
import subprocess
import sys

COURSE = Path(__file__).resolve().parents[1] / "courses/quantum-computing"


def run(*args):
    result = subprocess.run(
        [sys.executable, "-B", *args], cwd=COURSE,
        capture_output=True, text=True, timeout=30
    )
    if result.returncode:
        raise RuntimeError(result.stderr)
    return result.stdout.strip()


# A label may move to a later lesson when the underlying idea is taught there.
# Test the reading order without prescribing one example or a quiz per page.
def check_foundations(lessons):
    first = "\n".join(lessons[:7])
    assert '<code class="language-python">' not in first
    assert "01" in lessons[1] and "10" in lessons[1] and "11" in lessons[1]
    assert first.index("|0⟩") < first.index("state vector") < first.index("Born rule")
    terms = {word.casefold() for word in re.findall(r"<strong>(.*?)</strong>", "\n".join(lessons))}
    for term in (
        "physical system", "state", "preparation", "measurement", "outcome",
        "probability", "relative frequency", "conditional probability", "qubit",
        "ket", "amplitude", "basis", "Born rule", "superposition", "interference",
        "relative phase", "mixed state", "Hamiltonian", "Schrödinger equation",
        "quantum gate", "projective measurement", "postselection", "eigenstate",
        "expectation value", "position wavefunction", "probability density",
    ):
        assert term.casefold() in terms, term


def check(require_qiskit=False):
    has_sdk = find_spec("qiskit") is not None
    if require_qiskit and not has_sdk:
        raise SystemExit("Install Qiskit 2.x to run the SDK exercises. See README.md.")
    outline = (COURSE / "index.html").read_text()
    units = re.findall(r'<section id="unit-\d+">(.*?)</section>', outline, re.S)
    run("quantum_lab.py")
    if has_sdk:
        run("deutsch.py")
    lessons = []
    skipped = []
    checked = solutions = 0
    for number, unit in enumerate(units, 1):
        pages = re.findall(r'<a href="(.*?)"><small>\d+</small>', unit)
        assert pages
        for page in pages:
            text = (COURSE / page).read_text()
            lessons.append(text)
            title = re.search(r"<h1>(.*?)</h1>", text)[1]
            label = title + (' · Lab' if 'class="lab"' in text else '')
            assert f"</small>{label}</a>" in unit, page
            assert text.count('class="challenge"') == int(number > 1 and page == pages[-1]), page
            for solution in re.findall(r'aria-label="Python solution"><code>(.*?)</code>', text, re.S):
                run("-c", unescape(solution))
                solutions += 1
            traces = text.count('class="trace"')
            assert traces <= 1, page
            for marker in ('assets/trace.css', 'assets/trace.js', 'class="language-python"'):
                assert text.count(marker) == traces, (page, marker)
            if not traces:
                continue
            assert text.count('name="reason"') == 3, page
            assert re.search(r'data-reason="[012]"', text), page
            [(sample, expected)] = re.findall(
                r'<code class="language-python">(.*?)</code>.*?<samp>(.*?)</samp>',
                text, re.S
            )
            sample = unescape(sample)
            compile(sample, page, "exec")
            sdk = 'data-sdk="qiskit"' in text
            assert sdk == ("from qiskit" in sample), page
            if sdk and not has_sdk:
                skipped.append(page)
                continue
            actual = run("-c", sample)
            assert actual == unescape(expected), (page, actual, expected)
            checked += 1
    assert len(units) == 12 and len(lessons) == 85
    check_foundations(lessons[:21])
    print(f"Checked {len(lessons)} lessons, {checked} predictions and {solutions} worked programs.")
    if skipped:
        print("Qiskit unavailable. Skipped", ", ".join(["deutsch.py", *skipped]))
    elif has_sdk:
        print("Verified Qiskit predictions and all four Deutsch oracles.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-qiskit", action="store_true")
    check(parser.parse_args().require_qiskit)
