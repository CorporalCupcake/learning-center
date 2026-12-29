"""Check the 20 workshops, then test the exact archive in a disposable folder."""
import argparse
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import nbformat
from nbclient import NotebookClient

from check_format import main as check_format
from inventory import ARCHIVE, COURSE, ROOT, WEB, WORKSHOPS, notebooks


def files():
    return sorted({'README.md', 'requirements.txt', 'resources/pilot.py', 'resources/alerts.py',
                   'resources/nostro.py', 'resources/workshops.json', 'resources/data/settlement.csv',
                   'resources/data/schedules.csv', *notebooks()})


def links():
    allowed = set(files())
    references = [ref for project in WORKSHOPS for _, _, ref in project['workshops']]
    links = []
    for name, ref in zip(notebooks(), references, strict=True):
        book = nbformat.read(COURSE/name, 4)
        nbformat.validate(book)
        footer = book.cells[-1].source
        assert book.cells[-1].cell_type == 'markdown' and '**Mental model.**' in footer, name
        targets = {WEB + path for path in ref['lessons']}
        assert targets and {ARCHIVE + ref['path'], *targets} == set(re.findall(r'href="([^"]+)"', footer)), name
        for path in ref['lessons']:
            assert (ROOT/'courses'/path).is_file(), (name, path)
        for cell in book.cells:
            if cell.cell_type == 'code':
                assert not cell.outputs and cell.execution_count is None
                compile(cell.source, name, 'exec')
                continue
            for href in re.findall(r'\]\(([^)\s]+)\)|href="([^"]+)"',cell.source):
                links.append((name, ''.join(href)))
    print('Checked', sum(len(ref['lessons']) for ref in references), 'original web lessons')
    links.extend(('README.md',link) for link in re.findall(r'\]\(([^)\s]+)\)',(COURSE/'README.md').read_text()))
    for name, href in links:
        part = urlsplit(href)
        if part.scheme:
            assert part.scheme in ('http', 'https'), href
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(part.path)))
        assert target in allowed and (COURSE/target).is_file(), (name, target)
    for name in allowed:
        if name.endswith('.csv'):
            assert (COURSE/name).read_bytes() == (ROOT/'courses/banking-treasury/practice'/Path(name).name).read_bytes()
    print(f'Checked {len(notebooks())} notebooks and {len(links)} links')


def execute(temp):
    total = 0
    for name in notebooks():
        book = nbformat.read(temp/name, 4)
        NotebookClient(book, timeout=150, kernel_name='python3', record_timing=False).execute(
            cwd=str((temp/name).parent))
        for cell in book.cells:
            if cell.cell_type == 'code':
                assert cell.execution_count is not None
                total += 1
                for output in cell.outputs:
                    if output.output_type == 'stream' and output.name == 'stderr':
                        raise AssertionError((name, output.text))
        print(name, 'passed', flush=True)
    validate_workshops(temp)
    print(f'Executed {len(notebooks())} workshops and {total} code cells')


def validate_workshops(temp):
    portfolio = temp/'portfolio/workshops'
    records = {n: json.loads((portfolio/f'workshop-{n:02}.json').read_text()) for n in range(1, 21)}
    assert all(not r['note'] for r in records.values())
    assert len(list(portfolio.glob('[0-9][0-9]-*.md'))) == 5
    m = {n: r['metrics'] for n, r in records.items()}
    assert m[1]['stress_gap_aed'] == 2_500_000 and m[2]['forecast_short_days'] == 1
    assert round(m[2]['training_r2'], 4) == .6667 and round(m[2]['later_r2'], 4) == .1
    assert m[2]['later_mae_aed'] == 843750
    assert m[3]['expected_loss_aed'] == 1740 and not m[4]['limits_met']
    assert m[5]['pending_audits'] == 165 and m[6]['model_hits'] == 55
    assert m[6]['validation_tree_hits'] == 42 and m[6]['tiny_leaf_hits'] == 27
    assert m[6]['minimum_leaf_size'] == 40 and m[6]['revised_leaf_hits'] == 41
    assert m[7]['low_aed'] < 0 < m[7]['high_aed'] and not m[8]['eligible']
    assert m[7]['standard_error_aed'] == 199.66 and .35 < m[7]['randomisation_p_value'] < .39
    assert m[9]['hybrid_hits'] == 4 and m[10]['unsupported_answers'] == 0
    assert m[11]['adaptive_errors'] == 1 and m[12]['slowest_minutes'] == 19
    assert m[13]['nearest_preparation'] == 'opposite' and m[14]['base_success'] == 1
    assert m[15]['reference_price_aed'] == 313.6 and m[16]['hybrid_passes'] == 2
    assert m[15]['planned_draws'] == 34959 and m[15]['input_shift_aed'] == 19.6
    assert m[16]['pulse_duration'] == 1 and m[16]['tuning_shots'] == 300
    assert m[16]['usable_on_400_fresh_shots'] == 197
    assert m[17]['emergency_limit_lots'] == 2 and m[18]['validation_gain_aed'] == 980
    assert m[19]['peak_lots'] == 4 and not m[20]['committee_ready']
    assert m[19]['unfunded_eur'] == 20_000 and m[19]['net_aed'] == 130
    assert 'Unfunded after backup EUR 20,000' in (portfolio/'rehearsal-brief.md').read_text()
    assert (portfolio/'rehearsal-brief.md').exists() and not (portfolio/'committee-brief.md').exists()
    # Complete independent checkpoints in a disposable copy. Use a new period after the example.
    tasks = {
        2: [('last_guess = 5.0', 'last_guess = 3.5')],
        4: [('hedge_millions, proposed_line = 0, 7_100_000', 'hedge_millions, proposed_line = 7, 8_100_000')],
        5: [('repeat   = [0, 0, 0, 0', 'repeat   = [1, 0, 0, 0')],
        6: [('minimum = 40  # Try', 'minimum = 80  # Try')],
        11: [('return "adaptive"   # Replace', 'return "both" if alert in flagged else "adaptive"   # Replace')],
        12: [('return None  # Supply', 'return unsafe == 0 and report["slowest_minutes"] <= 18 and report["low_aed"] > 0  # Supply')],
        13: [('test_gates = [H]', 'test_gates = [rotation(Z, -90), H]')],
        14: [('reorder = CNOT', 'reorder = SWAP')],
        15: [('my_price = None', 'my_price = 333.20')],
        16: [('return None  # Replace', 'return encoding + queue + run + check <= 8 and misses == 0  # Replace')],
        18: [('proposal = None', 'proposal = dict(quiet=1, warning=5, missing=3)')],
        19: [('return None  # Replace', 'return lower > 0 and peak <= 2  # Replace'), ('start_day = 101', 'start_day = 141')],
        20: [('": "",', '": "Independent test entry",')],
    }
    for number, edits in tasks.items():
        name = notebooks()[number-1]
        book = nbformat.read(temp/name,4)
        for old, new in edits:
            target = next(c for c in book.cells if c.cell_type == 'code' and old in c.source)
            target.source = target.source.replace(old, new)
        if number == 2:
            book.cells.append(nbformat.v4.new_code_cell('''from math import isclose
assert (intercept, slope) == (3.5, 2.25)
assert isclose(forecast_scores(actual_four, [3.5] * 3 + [last_guess])["r2"], -1 / 3)
assert forecast_scores(actual_four, actual_four)["r2"] == 1
assert forecast_scores(actual_four, [4.25] * 4)["r2"] == 0
assert forecast_scores([3, 3], [2, 4]) == dict(mae=1, mse=1, rmse=1, r2=None)
assert isclose(baseline_stats["r2"], -1 / 15)'''))
        if number == 5:
            book.cells.append(nbformat.v4.new_code_cell('''rates, error = try_question(repeat)
assert rates == {0: 0, 1: 0.8} and abs(error - .1) < 1e-12
assert try_question(new) == ({0: 0.5, 1: 0.5}, .25)
for invalid in (rows + [rows[0]], [dict(rows[0], amount=None), rows[1]]):
    try:
        inspect_alerts(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected duplicate or missing input to stop the count")'''))
        if number == 6:
            book.cells.append(nbformat.v4.new_code_cell('''assert tiny["One group"] == (0.1091, 0.1066, 23)
assert tiny["Two questions"] == (0.0921, 0.0896, 42)
assert tiny["Amount splits"] == (0.0008, 0.19, 27)
assert minimum == 80 and new_hits == 42
assert [tuple(round(x, 3) for x in refit(day)[1:]) for day in (1, 31)] == [(1, .508), (0, .455)]'''))
        if number == 13:
            book.cells.append(nbformat.v4.new_code_cell('''assert separated and rates[0] < 1e-12
assert uninterrupted < 1e-12 and isclose(interrupted, 0.5)
assert all(isclose(rates[0], .1) for rates in noise_tests(1).values())
assert noise_tests(0)["Readout"] == (.1, .9, .1)
assert noise_tests(0)["Relaxation"] == (0, 1, 0)
for fault in ("Dephasing", "Relaxation"):
    assert isclose(noise_tests(2)[fault][0], .18)
assert noise_tests(2)["Dephasing"][1] == 1
assert isclose(noise_tests(2)["Relaxation"][1], .4096)
for gate, expected in [(X, (1, 0)), (Y, (1, 1)), (Z, (0, 1))]:
    assert (round(chance_one(gate(morning))), round(chance_one(H(gate(H(morning)))))) == expected
    turn = rotation(gate, 180)
    q = states["quarter"]
    assert all(abs(a + 1j * b) < 1e-12 for a, b in zip(turn(q), gate(q)))
assert isclose(chance_one(rotation(Y, 60)(morning)), 0.25)
assert isclose(chance_one(H(rotation(X, 90)(morning))), 0.5)
assert chance_one(H(rotation(Y, 90)(morning))) < 1e-12'''))
        if number == 14:
            book.cells.append(nbformat.v4.new_code_cell('''assert wiring_ok and desk_plan == "01" and eligible(desk_plan)
for gate, expected in [(CNOT, ["00", "01", "11", "10"]), (SWAP, ["00", "10", "01", "11"])]:
    assert [gate(prepare(p)) for p in plans] == [prepare(p) for p in expected]
assert entangled(pair) and readout(pair) == {"00": 0.5, "11": 0.5}
assert readout(undo(pair)) == {"00": 1}
assert all(readout(undo(prepare(p))) == {"00": .5, "10": .5} for p in ("00", "11"))
for state in [*(prepare(p) for p in plans), pair]:
    assert all(abs(a-b) < 1e-12 for a, b in zip(timed_flip(state, 1), CNOT(state)))
assert readout(timed_flip(prepare("10"), .5)) == {"10": .5, "11": .5}
assert readout(timed_flip(prepare("10"), 2)) == {"10": 1}
assert readout(H_A(CNOT(prepare("00")))) == {"00": 0.5, "10": 0.5}'''))
        if number == 15:
            book.cells.append(nbformat.v4.new_code_cell('''assert isclose(reported, .3488)
assert isclose(mitigate(reported, .08), flag_rate)
assert round(reported * cap * discount - price, 2) == 28.22
assert round(mitigate(reported, .05) * cap * discount - price, 2) == 11.76'''))
        if number == 16:
            book.cells.append(nbformat.v4.new_code_cell('''for duration in (0, .5, .75, 1, 2):
    p = analog_pulse(duration)
    assert isclose(sum(p.values()), 1) and p["11"] == 0
    assert 0 <= p["01"] == p["10"] <= .5
assert isclose(analog_pulse(.5)["01"], .25)
assert isclose(analog_pulse(2)["00"], 1)
assert tune_pulse(shots=5, seed=3) == .5'''))
        if number == 18:
            book.cells.append(nbformat.v4.new_code_cell('''r1, fit1, gain1, gap1 = compare_metrics(dict.fromkeys(control, 1))
r5, fit5, gain5, gap5 = compare_metrics(dict.fromkeys(control, 5))
assert round(r1, 3) == round(r5, 3) == .858
assert (round(fit1, 3), gain1, gap1) == (.717, -760, 4)
assert (round(fit5, 3), gain5, gap5) == (-.185, -80, 0)'''))
        if number == 20:
            book.cells.append(nbformat.v4.new_code_cell('''from pilot import first_replay
assert ready and state(result(12)) == "Add your decision"
assert first_replay({"quiet": 2}, 141)["quiet"] == 1
assert result(4)["metrics"]["limits_met"] and result(11)["metrics"]["routing_passed"]
assert result(16)["metrics"]["acceptance_checked"]
record(1, {"amount": 4}, note="Independent explanation")
record(1, {"amount": 4})
assert state(result(1)) == "Decision recorded"
record(1, {"amount": 5})
assert result(1)["note"] == "Independent explanation" and state(result(1)).startswith("Results changed")'''))
        NotebookClient(book,timeout=60,kernel_name='python3').execute(cwd=str((temp/name).parent))
    assert 'Independent test entry' in (portfolio/'committee-brief.md').read_text()
    assert len((portfolio/'committee-watchlist.csv').read_text().splitlines()) == 5
    print('Passed starter, independent submission, unseen-period and note persistence checks')


def test_download(publish):
    os.environ.update(PYDEVD_DISABLE_FILE_VALIDATION='1', PYTHONDONTWRITEBYTECODE='1')
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        archive = temp/'weekend-bank.zip'
        entries = {'weekend-bank/'+name: name for name in files()}
        with ZipFile(archive, 'w') as z:
            for dest, name in entries.items():
                info = ZipInfo(dest)
                info.external_attr = 0o100644 << 16
                z.writestr(info, (COURSE/name).read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(archive) as z:
            assert not z.testzip() and set(z.namelist()) == set(entries)
            assert sum(name.endswith('.ipynb') for name in z.namelist()) == 20
            z.extractall(temp)
        execute(temp/'weekend-bank')
        if publish:
            shutil.copyfile(archive, COURSE/archive.name)
            print(f'Packaged {len(entries)} verified files in {archive.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute', action='store_true', help='Test the portable course in fresh kernels')
    parser.add_argument('--package', action='store_true', help='Run the tests and save the verified ZIP')
    args = parser.parse_args()
    check_format()
    links()
    if args.execute or args.package:
        test_download(args.package)
