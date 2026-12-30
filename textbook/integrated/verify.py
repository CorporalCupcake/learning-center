"""Check the 28 workshops, then test the exact archive in a disposable folder."""
import argparse
import csv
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
                   'resources/data/schedules.csv', 'resources/research.py',
                   'resources/data/tsla-calls.csv', *notebooks()})


def links():
    allowed = set(files())
    references = [ref for project in WORKSHOPS for _, _, ref in project['workshops']]
    blockchain = 'blockchain-crypto-stablecoins'
    lessons = {f'{blockchain}/{p.name}' for p in (ROOT/'courses'/blockchain).glob('*.html')
               if p.name != 'index.html'}
    assert {page for ref in references[24:] for page in ref['lessons']} == lessons
    links = []
    readings = []
    for name, ref in zip(notebooks(), references, strict=True):
        book = nbformat.read(COURSE/name, 4)
        nbformat.validate(book)
        if name.startswith('01-treasury/'):
            readings.append(check_reading(book, name))
        else:
            source = '\n'.join(cell.source for cell in book.cells if cell.cell_type == 'code')
            assert 'record(' in source and 'metrics' in source, name
            if int(Path(name).name[:2]) in (13, 14, 15, 16, 24):
                assert 'from qiskit' in source and '.run(' in source, name
        footer = book.cells[-1].source
        assert book.cells[-1].cell_type == 'markdown' and '**Mental model.**' in footer, name
        targets = {WEB + path for path in ref['lessons']}
        if 'path' in ref:
            targets.add(ARCHIVE + ref['path'])
        assert targets and targets == set(re.findall(r'href="([^"]+)"', footer)), name
        for path in ref['lessons']:
            assert (ROOT/'courses'/path).is_file(), (name, path)
        for cell in book.cells:
            if cell.cell_type == 'code':
                assert not cell.outputs and cell.execution_count is None
                compile(cell.source, name, 'exec')
                continue
            for href in re.findall(r'\]\(([^)\s]+)\)|href="([^"]+)"',cell.source):
                links.append((name, ''.join(href)))
    check_worked_figures(readings)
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
        if name.endswith('tsla-calls.csv'):
            with (COURSE/name).open(newline='') as stream:
                rows = list(csv.DictReader(stream))
            assert [float(r['strike']) for r in rows] == list(range(190, 291, 5))
            assert all(0 < float(r['bid']) <= float(r['ask']) and float(r['spot']) == 238.33
                       and r['quote_date'] == '2023-08-25' and r['expiry'] == '2023-09-15' for r in rows)
        elif name.endswith('.csv'):
            assert (COURSE/name).read_bytes() == (ROOT/'courses/banking-treasury/practice'/Path(name).name).read_bytes()
    print(f'Checked {len(notebooks())} notebooks and {len(links)} links')


def check_reading(book, name):
    assert all(cell.cell_type == 'markdown' for cell in book.cells), name
    assert not {'kernelspec', 'language_info'}.intersection(book.metadata), name
    body = '\n'.join(cell.source for cell in book.cells)
    assert '**Move on when**' in body and body.count('<details>') >= 2, name
    assert not re.search(r'`|<code>|setup cell|save your decision|rerun|kernel', body, re.I), name
    return body


def check_worked_figures(readings):
    cash, credit = readings
    peak = 5 + 4.5 - 3
    assert f'{peak:g} − 4 = **{peak - 4:g} million**' in cash
    expected_loss = 2 * 40_000 / 100
    assert f'AED {expected_loss:,.0f}' in credit and f'**{2900 - expected_loss:,.0f}**' in credit
    assert f'{peak + .1 + .02:.2f} million' in credit


def execute(temp):
    total = 0
    for number, name in enumerate(notebooks(), 1):
        book = nbformat.read(temp/name, 4)
        if number <= 2:
            check_reading(book, name)
            print(name, 'passed as reading', flush=True)
            continue
        NotebookClient(book, timeout=150, kernel_name='python3', record_timing=False).execute(
            cwd=str((temp/name).parent))
        if number == 3:
            setup = next(c for c in book.cells if 'setup' in c.metadata.get('tags', []))
            dashboard = ''.join(out.get('text', '') for out in setup.outputs)
            assert 'Reading · self-checks' in dashboard and 'Next · 03 ' in dashboard, dashboard
        for cell in book.cells:
            if cell.cell_type == 'code':
                assert cell.execution_count is not None
                total += 1
                for output in cell.outputs:
                    if output.output_type == 'stream' and output.name == 'stderr':
                        raise AssertionError((name, output.text))
        print(name, 'passed', flush=True)
    validate_workshops(temp)
    print(f'Checked 2 readings and executed {len(notebooks()) - 2} workshops with {total} code cells')


def validate_workshops(temp):
    portfolio = temp/'portfolio/workshops'
    assert not any((portfolio/f'workshop-{n:02}.json').exists() for n in range(1, 3))
    records = {n: json.loads((portfolio/f'workshop-{n:02}.json').read_text()) for n in range(3, len(notebooks()) + 1)}
    assert all(not r['note'] for r in records.values())
    assert len(list(portfolio.glob('[0-9][0-9]-*.md'))) == 8
    m = {n: r['metrics'] for n, r in records.items()}
    assert m[3]['visible_contracts'] == 16 and m[3]['withheld'] == 5 and not m[3]['feed_checked']
    assert m[3]['strike_pearson'] == -.9464 and m[3]['strike_spearman'] == -1
    assert m[4]['neighbour_r2'] == .999845 and m[4]['neighbour_inside'] == 0
    assert m[5]['pending_audits'] == 165 and m[6]['model_hits'] == 55
    assert m[6]['validation_tree_hits'] == 42 and m[6]['tiny_leaf_hits'] == 26
    assert m[6]['minimum_leaf_size'] == 40 and m[6]['revised_leaf_hits'] == 36
    assert m[7]['low_aed'] < 0 < m[7]['high_aed'] and not m[8]['eligible']
    assert m[7]['standard_error_aed'] == 199.66 and .35 < m[7]['randomisation_p_value'] < .39
    assert m[9]['hybrid_hits'] == 4 and m[10]['unsupported_answers'] == 0
    assert m[11]['adaptive_errors'] == 1 and m[12]['slowest_minutes'] == 19
    assert m[13]['nearest_preparation'] == 'opposite' and m[14]['base_success'] == 1
    assert m[15]['reference_price_aed'] == 313.6 and m[16]['hybrid_passes'] == 2
    assert m[15]['planned_draws'] == 34959 and m[15]['input_shift_aed'] == 19.6
    assert m[15]['circuit_price_aed'] == 313.6 and m[15]['shots_used'] == 800
    assert m[15]['preparation_calls'] == 3600
    assert m[16]['pulse_duration'] == .75 and m[16]['tuning_shots'] == 300
    assert m[16]['usable_on_400_fresh_shots'] == 176
    assert m[17]['emergency_limit_lots'] == 2 and m[18]['validation_gain_aed'] == 980
    assert m[19]['peak_lots'] == 4 and not m[20]['committee_ready']
    assert m[19]['unfunded_eur'] == 20_000 and m[19]['net_aed'] == 130
    assert all(m[n]['correct'] == 4 and not m[n]['live_requested'] for n in (21, 22))
    assert not m[23]['transfer_checked'] and not m[24]['sampler_checked']
    assert m[24]['analytic_usd'] == 2.118472 and m[24]['grid_usd'] == m[24]['circuit_usd'] == 2.117971
    assert m[25]['unique_events'] == 3 and m[25]['total_fee_gwei'] == 1_600_000
    assert m[26]['monday_paid_usd'] == 20_000_000 and m[26]['saturday_waiting_usd'] == 5_000_000
    assert m[27]['protected_slots'] == 0 and m[27]['released_slots'] == 2
    assert m[28]['prior_checks'] == 0 and m[28]['break_even_payments'] == 20_000
    assert not any((m[25]['receipt_checked'], m[26]['ladder_checked'],
                    m[27]['depth_checked'], m[28]['reconciliation_checked']))
    assert 'Unfunded after backup EUR 20,000' in (portfolio/'rehearsal-brief.md').read_text()
    assert (portfolio/'rehearsal-brief.md').exists() and not (portfolio/'committee-brief.md').exists()
    # Complete independent checkpoints in a disposable copy. Use a new period after the example.
    tasks = {
        3: [('return True  # Replace with your feed checks.',
            '''complete = frame[list(numeric) + ["quote_date", "expiry"]].notna().all().all()
    unique = not frame.duplicated(keys).any()
    sane = (frame.bid.gt(0) & frame.bid.le(frame.ask)).all()
    return bool(not frame.empty and complete and unique and sane)''')],
        4: [('return None  # Create the pipeline and fit it.',
             'return make_pipeline(StandardScaler(), PolynomialFeatures(degree=2, include_bias=False), '
             'Ridge(alpha=.01)).fit(inputs, target)'),
            ('repair = None  # Build your interpolator.',
             'repair = PchipInterpolator(train.strike, y, extrapolate=False)')],
        5: [('repeat   = [0, 0, 0, 0', 'repeat   = [1, 0, 0, 0'),
            ('return row["repeat"]  # Short shift', 'return (row["repeat"], row["new"])')],
        6: [('minimum = 40  # Try', 'minimum = 80  # Try'),
            ('second_cutoff = 40_000', 'second_cutoff = 39_500'),
            ('return None  # Your forest', '''forest = RandomForestClassifier(
        n_estimators=50, min_samples_leaf=40, random_state=6)
    forest.fit(flags(training), training["issue"])
    return forest.predict_proba(flags(incoming))[:, 1]''')],
        7: [('return None  # Replace with a decision using the interval.', 'return bounds[0] > 0'),
            ('extra_cost = 0', 'extra_cost = 120')],
        8: [('return model.predict_proba(flags(inputs))[:, 1]  # Your proposal',
             'return model.predict_proba(flags(inputs.assign(repeat=False)))[:, 1]')],
        9: [('return None  # Replace with your request-specific search.', '''visible_now = eligible(day, role)
    if not visible_now:
        return None
    fresh = TfidfVectorizer()
    rows = fresh.fit_transform(visible_now.values())
    scores = cosine_similarity(fresh.transform([question]), rows)[0]
    return list(visible_now)[scores.argmax()] if scores.max() > 0 else None'''),
            ('translations = {}', 'translations = {"إشعار": "notice", "مكرر": "duplicate"}')],
        10: [('# Add your cases here.', '''("settled", "eligible", '{"answer":"eligible","reference":"T1"}'),
    ("notice", "wait", '{"answer":"wait","reference":"T2","confidence":0.99}'),''')],
        11: [('return "adaptive"   # Replace', 'return "both" if alert in flagged else "adaptive"   # Replace')],
        12: [('return None  # Supply',
              'return unsafe == 0 and report["slowest_minutes"] <= 18 and report["low_aed"] > 0  # Supply')],
        13: [('# Add one gate to test here, before measurement.', 'test.h(0)'),
             ('qc.ry(degrees, 0)', 'qc.ry(radians(degrees), 0)'),
             ('return None  # Write your Qiskit circuit here.', '''qc = preparation.copy()
    qc.sdg(0)
    qc.h(0)
    return qc''')],
        14: [('qc.cx(B, A)  # The supplier', 'qc.cx(A, B)  # The supplier'),
             ('# Exchange the states before the rest of the circuit.', 'qc.swap(A, B)'),
             ('# Add gates that mark both plans with A in the morning.', 'qc.x(A)\n    qc.z(A)\n    qc.x(A)')],
        15: [('candidate = payoff_circuit(weights)', 'candidate = payoff_circuit(market_weights)'),
             ('candidate_state.probabilities([0])[1]', 'candidate_state.probabilities([flag])[1]')],
        16: [('return None  # Return the four ideal probabilities.',
              'return Statevector.from_instruction(bind(duration)).probabilities()'),
             ('return None  # Replace with your acceptance rule.',
              'return encoding + queue + run + check <= 8 and misses == 0')],
        17: [('daily_fee = 0', 'daily_fee = 6')],
        18: [('proposal = None', 'proposal = dict(quiet=1, warning=5, missing=3)')],
        19: [('return None  # Replace', 'return lower > 0 and peak <= 2  # Replace'),
             ('start_day = 101', 'start_day = 141'),
             ('return signal  # Replace this line to check the file date.',
              'return signal if file_day == booking_day else "missing"')],
        20: [('": "",', '": "Independent test entry",')],
        21: [('return [card for score, card in ranked[:2]]  # Filter out zero scores.',
              'return [card for score, card in ranked[:2] if score > 0]'),
             ('return False  # Your evidence check', 'return candidate == citation(card)')],
        22: [('return None  # Your dispatch',
              'return evidence.get(request.workshop) if request.workshop == approved else None'),
             ('return None  # Your limit test',
              'return value >= limit if direction == "at least" else value <= limit')],
        23: [('return None  # Replace with two fits and two prices.', '''low = implied(source, quotes.loc[source, "bid"])
    high = implied(source, quotes.loc[source, "ask"])
    return call(other, low), call(other, high)''')],
        24: [('measured.measure(0, 0)  # Repair the payout measurement.',
              'measured.measure(circuit.num_qubits - 1, 0)')],
        25: [('return row.get("status") == 1  # Repair the evidence check.',
              '''return (row.get("status") == 1 and row.get("kind") == "Transfer"
            and row.get("final") is True and row.get("block") in blocks
            and all(row.get(k) == v for k, v in expected.items()))''')],
        26: [('due = new  # Carry forward unpaid requests.', 'due = overdue + new')],
        27: [('return units * levels[0][1], 0  # Respect depth and report any unfilled amount.',
              '''cash = D("0")
    for size, price in sorted(levels, key=lambda level: level[1], reverse=True):
        take = min(units, size)
        cash += take * price
        units -= take
        if units == 0:
            break
    return cash, units''')],
        28: [('return "paid" if statement else "open"  # Check the independent evidence.',
              '''entries = {}
    for row in statement:
        if row["payout"] != order["payout"]:
            continue
        key = row["entry"]
        if key in entries and entries[key] != row:
            return "investigate"
        entries[key] = row
    if not entries:
        return "open"
    if len(entries) != 1:
        return "investigate"
    row = next(iter(entries.values()))
    if any(row[k] != v for k, v in order.items()):
        return "investigate"
    return "paid" if row["usable"] is True else "held"''')],
    }
    checks = {
        3: 'assert not failed and not usable(visible.assign(spot=float("nan")))',
        4: 'assert curve_ok and safe and score(repair(requests.strike))["inside"] == 3',
        5: '''assert gain == 48
rates, error = try_question(repeat)
assert rates == {0: 0, 1: 0.8} and abs(error - .1) < 1e-12
assert try_question(new) == ({0: 0.5, 1: 0.5}, .25)
for invalid in (rows + [rows[0]], [dict(rows[0], amount=None), rows[1]]):
    try:
        inspect_alerts(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected duplicate or missing input to stop the count")''',
        6: '''assert independent_fit_checked
assert round(development["large"].corr(development["second_large"]), 3) == .966
assert tiny["One group"] == (0.1091, 0.1066, 23)
assert tiny["Two questions"] == (0.0921, 0.0896, 42)
assert tiny["Amount splits"] == (0.0008, 0.1903, 26)
assert minimum == 80 and new_hits == 40
assert [tuple(round(x, 3) for x in refit(day)[1:]) for day in (1, 31)] == [(1, .508), (0, .39)]''',
        7: 'assert decisions == [False, False, True] and round(adjusted, 2) == -28.33',
        8: 'assert metrics["gain"] == -1 and not metrics["eligible"]',
        9: '''assert metrics["scope_checked"] and metrics["language_hits"] == 2
assert find_policy("desk exception", 20, "ops") is None
assert find_policy("separate buffer", 16, "ops") == "L2"''',
        10: 'assert strict_new == (2, 0, 7)',
        11: 'assert metrics["routing_passed"]',
        12: 'assert metrics["rule_checked"]',
        13: '''assert metrics["circuit_checks"] and counts == [{"0": 256}, {"1": 256}]
def inplace(qc):
    qc.sdg(0)
    qc.h(0)
    return qc
assert not check_phase(inplace) and check_phase(phase_test)
direct = backend.run(instrumented(False), shots=512, seed_simulator=13).result().get_counts()
logged = backend.run(instrumented(True), shots=512, seed_simulator=13).result().get_counts()
assert direct == {"0": 512} and 200 < logged["1"] < 312''',
        14: '''assert metrics["circuit_checks"] and desk_plan == "01" and .4 < higher < .6 and smaller == 0
assert Operator(timed_link(1)).equiv(Operator(reference))
assert readout(bell.compose(undo)) == {"00": 1.}''',
        15: '''assert isclose(reported, .3488)
assert isclose(mitigate(reported, .08), flag_rate)
assert round(reported * cap * discount - price, 2) == 28.22
assert round(mitigate(reported, .05) * cap * discount - price, 2) == 11.76
assert repricing_checked and isclose(reprice([0, 1, 0]), 392)
assert isclose(Statevector.from_instruction(experiment(1)).probabilities([flag])[1], .946688)
assert sum(sample_flag(base, 50, seed=123).values()) == 50''',
        16: '''assert metrics["acceptance_checked"] and model_checked
assert [round(x, 5) for x in risk_pair(5, 0)] == [.25, .75]
assert [round(x, 5) for x in risk_pair(30, 0)] == [0, 0]''',
        17: 'assert metrics["revised_quote_checked"]',
        18: '''r1, fit1, gain1, gap1 = compare_metrics(dict.fromkeys(control, 1))
r5, fit5, gain5, gap5 = compare_metrics(dict.fromkeys(control, 5))
assert round(r1, 3) == round(r5, 3) == .858
assert (round(fit1, 3), gain1, gap1) == (.717, -760, 4)
assert (round(fit5, 3), gain5, gap5) == (-.185, -80, 0)''',
        19: 'assert metrics["freshness_checked"] and metrics["rule_checked"]',
        20: '''from pilot import first_replay
assert ready and state(result(12)) == "Add your decision"
assert first_replay({"quiet": 2}, 141)["quiet"] == 1
assert not result(2) and result(11)["metrics"]["routing_passed"]
assert result(16)["metrics"]["acceptance_checked"]''',
        21: 'assert retrieval_ok and grounding_checked and correct == 6',
        22: 'assert dispatch_checked and correct == 8 and unsupported == 0',
        23: 'assert transfer_checked and abs(project_band(240, 245)[0] - 7.43193517307914) < 1e-8',
        24: '''assert test_wires(5) and abs(analytic - grid_price) < .001 and quote_low < noisy < quote_high
assert abs(grid_price - circuit_price) < 1e-9 and not inside_market and sampler_checked
from pilot import result, state
record(5, {"amount": 4}, note="Independent explanation")
record(5, {"amount": 4})
assert state(result(5)) == "Decision recorded"
record(5, {"amount": 5})
assert result(5)["note"] == "Independent explanation" and state(result(5)).startswith("Results changed")''',
        25: '''assert metrics["receipt_checked"] and len(seen) == 1
assert not matches(event, ticket, set()) and matches(event, ticket, accepted)
assert sum(fees.values()) == Decimal("0.0016")''',
        26: '''assert metrics["ladder_checked"] and metrics["monday_paid_usd"] == 25_000_000
assert metrics["reserve_gap_usd"] == 300_000 and metrics["delayed_peak_usd"] == 25_000_000
assert early.overdue.max() == 0 and ladder.overdue.max() == 500
assert audit.loc["extra receipt", "bridge_gap"] == 1 and audit.loc["base", "issuer_gap"] == 0''',
        27: '''assert metrics["depth_checked"] and batch_usd == D("988300")
assert sell(100, []) == (0, 100) and sell(123, bids) == (D("122.877"), 0)
assert metrics["normal_minutes"] == 72 and metrics["repair_minutes"] == 312
assert routes.loc["Hold and repair", "sar_saved"] == -30''',
        28: '''assert metrics["reconciliation_checked"] and metrics["prior_checks"] == 3
assert errors == [] and reconcile(instruction, list(reversed(tests[3][1]))) == "investigate"
assert intake(100_000, next_orders, D("0.99"), True, False) == [
    ("P25", "reserve", 0), ("P26", "decline", 0)]
assert all(row[1] == "pause" for row in intake(200_000, next_orders, D("1.0"), False, False))
assert economics(25_000, 5, D("0.04")) == (40_000, -75_000)
assert economics(25_000, 5, D("0.16")) == (None, -225_000)
assert metrics["annual_result_sar"] == 50_000''',
    }
    assert tasks.keys() == checks.keys() == records.keys()
    for number, edits in tasks.items():
        name = notebooks()[number-1]
        book = nbformat.read(temp/name, 4)
        for old, new in edits:
            matches = [c for c in book.cells if c.cell_type == 'code' and old in c.source]
            assert len(matches) == 1, (number, old)
            matches[0].source = matches[0].source.replace(old, new)
        book.cells.append(nbformat.v4.new_code_cell(checks[number]))
        NotebookClient(book, timeout=150, kernel_name='python3').execute(cwd=str((temp/name).parent))
        print(name, 'independent exercise passed', flush=True)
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
            assert sum(name.endswith('.ipynb') for name in z.namelist()) == len(notebooks())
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
