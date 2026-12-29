"""Verify structure, run in a disposable copy and package only distribution files."""
import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import nbformat
from nbclient import NotebookClient

from compare import compare
from check_format import main as check_format
from inventory import COURSE, OUT, ROOT, PROJECTS, REFERENCE, RESOURCES, core_books, notebooks, route, source, write_csv


def example(n):
    return 'resources/examples/' + Path(PROJECTS[n]['file']).stem + '.json'


def files():
    names = {'requirements.txt', 'README.md', 'resources/desk.py', 'resources/deutsch.py',
             'resources/quantum_lab.py', 'resources/projects.json', 'resources/examples/brief.md',
             'reference/README.md', 'reference/manifest.json'}
    names.update('reference/'+f+'.csv' for f in ('lessons','units','topics','references','coverage-audit','execution'))
    for folder,pattern in [('labs','[ABQ][0-9][0-9][0-9].html'), ('figures','[ABQ][0-9][0-9][0-9]-*.svg')]:
        names.update(p.relative_to(OUT).as_posix() for p in (RESOURCES/folder).glob(pattern))
    names.update('resources/data/'+f for f in ('issuer.csv','schedules.csv','settlement.csv'))
    names.update(example(i) for i in PROJECTS[8]['requires'])
    portable = {'README.md', 'requirements.txt', 'resources/pilot.py', 'resources/alerts.py',
                'resources/nostro.py', 'resources/workshops.json', 'resources/data/settlement.csv',
                'resources/data/schedules.csv', *notebooks()}
    portable.update('library/'+name for name in names)
    return sorted(portable)


def links():
    books = {name:nbformat.read(source(name),4) for name in notebooks()}
    assert len(books) == len(notebooks())
    titles, links, lessonids = {}, [], set()
    figures = set()
    labs = set()
    for name,book in books.items():
        nbformat.validate(book)
        anchors = []
        for cell in book.cells:
            src = cell.source
            if cell.cell_type=='code':
                assert not cell.outputs and cell.execution_count is None
                compile(src,name,'exec')
                labs.update(re.findall(r'lab\("([ABQ]\d+)"\)',src))
                continue
            anchors.extend(re.findall(r'<a id="([^"]+)"',src))
            for href in re.findall(r'\]\(([^)\s]+)\)|href="([^"]+)"',src):
                links.append((name, ''.join(href)))
            figures.update('library/'+f for f in re.findall(r'resources/figures/[\w-]+\.svg',src))
            if 'lesson' in cell.metadata:
                lessonids.add(cell.metadata.lesson)
        titles[name]=set(anchors)
        assert len(titles[name])==len(anchors),name
    assert len(lessonids)==350
    for name in ['README.md','library/README.md','library/reference/README.md','library/resources/examples/brief.md']:
        links.extend((name,link) for link in re.findall(r'\]\(([^)\s]+)\)',source(name).read_text()))
    for table in ('lessons','topics','coverage-audit'):
        # The CSV paths are relative to the library for the lookup notebook.
        with (REFERENCE/f'{table}.csv').open() as f:
            for row in csv.DictReader(f):
                links.append(('library/'+table,row.get('study') or row['destination']))
                if 'project' in row:
                    links.append(('library/'+table,row['project']))
    allowed=set(files())
    for name,href in links:
        part=urlsplit(href)
        if href.startswith('https://github.com/CorporalCupcake/learning-center/blob/main/textbook/integrated/library/'):
            assert source('library/'+part.path.split('/library/',1)[1]).is_file(), href
        if part.scheme:
            assert part.scheme in ('http','https'),href
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(part.path))) if part.path else name
        assert target.startswith('library/') == name.startswith('library/'), (name, href)
        assert target in allowed and source(target).exists(), (name,target)
        if part.fragment:
            assert unquote(part.fragment) in titles[target],(name,href)
    assert figures=={p for p in allowed if p.endswith('.svg')}
    assert labs=={Path(p).stem for p in allowed if p.startswith('library/resources/labs/')}
    assert len(labs)==42
    for p in figures:
        el = ET.parse(source(p)).getroot()
        assert 'viewBox' in el.attrib and '#applied-' not in source(p).read_text()
    for name in ('deutsch.py','quantum_lab.py'):
        assert (RESOURCES/name).read_bytes()==(ROOT/'quantum-computing'/name).read_bytes()
    for p in (COURSE/'resources/data').glob('*.csv'):
        assert p.read_bytes() == (RESOURCES/'data'/p.name).read_bytes()
    for p in (RESOURCES/'data').glob('*.csv'):
        assert p.read_bytes()==(ROOT/'banking-treasury/practice'/p.name).read_bytes()
    print(f'Checked {len(books)} notebooks, {len(links)} links and map entries, {len(figures)} diagrams and {len(labs)} controls')
    return books


def execute(books, refresh):
    os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                      PYDEVD_DISABLE_FILE_VALIDATION='1', PYTHONDONTWRITEBYTECODE='1')
    with TemporaryDirectory() as folder:
        temp = Path(folder)
        for name in files():
            if name in ('library/reference/manifest.json', 'library/reference/execution.csv'):
                continue
            (temp/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source(name),temp/name)
        report = []
        for name,book in sorted(books.items()):
            # Every new client starts a fresh kernel. Only explicit on-disk results transfer.
            client = NotebookClient(book,timeout=150,kernel_name='python3',record_timing=False)
            client.execute(cwd=str((temp/name).parent))
            codes = [c for c in book.cells if c.cell_type=='code']
            assert all(c.execution_count is not None for c in codes)
            for c in codes:
                for o in c.outputs:
                    if o.output_type=='stream' and o.name=='stderr':
                        raise AssertionError((name,o.text))
            plots = sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs)
            report.append(dict(notebook=name,sha256=sha256(source(name).read_bytes()).hexdigest(),
                               code_cells=len(codes),plots=plots,result='passed'))
            print(name, len(codes), 'cells,', plots, 'plots',flush=True)
        validate_workshops(temp)
        dest = temp/'library/portfolio'
        assert not list(dest.glob('*.txt')), 'Run All must never claim learner evidence'
        assert json.loads((dest/'08.json').read_text())['metrics']['days']==299
        assert json.loads((dest/'01.json').read_text())['metrics']['late_aed']==6500000
        replay = json.loads((dest/'replay.json').read_text())['files']
        assert all(p['file'] in replay for p in PROJECTS.values())
        assert all(f'portfolio/{i:02}.json' in replay for i in PROJECTS[8]['requires'])
        assert 'local result files' in (dest/'brief.md').read_text()
        if refresh:
            for i in PROJECTS[8]['requires']:
                shutil.copyfile(dest/f'{i:02}.json', OUT/example(i))
            shutil.copyfile(dest/'brief.md', RESOURCES/'examples/brief.md')
        # Verify the cold-start path and both writing and retaining a personal milestone.
        shutil.rmtree(dest)
        cap = nbformat.read(OUT/PROJECTS[8]['file'],4)
        cap.cells.append(nbformat.v4.new_code_cell('''from desk import checkpoint, PORTFOLIO
checkpoint("1.1", "Independent explanation")
checkpoint("1.1")
assert (PORTFOLIO/"1.1.txt").read_text().strip()=="Independent explanation"'''))
        NotebookClient(cap,timeout=150,kernel_name='python3').execute(cwd=str(temp/'library'))
        assert 'includes example results' in (dest/'brief.md').read_text()
        replay = json.loads((dest/'replay.json').read_text())['files']
        assert all(example(i) in replay for i in PROJECTS[8]['requires'])
        write_csv('execution.csv',report)
        print('Executed',len(books),'notebooks and',sum(r['code_cells'] for r in report),'code cells')
        print('Capstone passed with both local results and labelled worked examples.')


def validate_workshops(temp):
    portfolio = temp/'portfolio/workshops'
    records = {n: json.loads((portfolio/f'workshop-{n:02}.json').read_text()) for n in range(1, 21)}
    assert all(not r['note'] for r in records.values())
    assert len(list(portfolio.glob('[0-9][0-9]-*.md'))) == 5
    m = {n: r['metrics'] for n, r in records.items()}
    assert m[1]['stress_gap_aed'] == 2_500_000 and m[2]['forecast_short_days'] == 1
    assert m[3]['expected_loss_aed'] == 1740 and not m[4]['limits_met']
    assert m[5]['pending_audits'] == 165 and m[6]['model_hits'] == 55
    assert m[7]['low_aed'] < 0 < m[7]['high_aed'] and not m[8]['eligible']
    assert m[9]['hybrid_hits'] == 4 and m[10]['unsupported_answers'] == 0
    assert m[11]['adaptive_errors'] == 1 and m[12]['slowest_minutes'] == 19
    assert m[13]['nearest_preparation'] == 'opposite' and m[14]['base_success'] == 1
    assert m[15]['reference_price_aed'] == 313.6 and m[16]['hybrid_passes'] == 2
    assert m[17]['emergency_limit_lots'] == 2 and m[18]['validation_gain_aed'] == 980
    assert m[19]['peak_lots'] == 4 and not m[20]['committee_ready']
    assert (portfolio/'rehearsal-brief.md').exists() and not (portfolio/'committee-brief.md').exists()
    # Complete independent checkpoints in a disposable copy. Use a new period after the example.
    tasks = {
        4: [('hedge_millions, proposed_line = 0, 7_100_000', 'hedge_millions, proposed_line = 7, 8_100_000')],
        11: [('return "adaptive"   # Replace', 'return "both" if alert in flagged else "adaptive"   # Replace')],
        12: [('return None  # Supply', 'return unsafe == 0 and report["slowest_minutes"] <= 18 and report["low_aed"] > 0  # Supply')],
        16: [('return None  # Replace', 'return encoding + queue + run + check <= 8 and misses == 0  # Replace')],
        18: [('proposal = None', 'proposal = dict(quiet=1, warning=5, missing=3)')],
        19: [('return None  # Replace', 'return lower > 0 and peak <= 2  # Replace'), ('start_day = 101', 'start_day = 141')],
        20: [('": "",', '": "Independent test entry",')],
    }
    for number, edits in tasks.items():
        name = core_books()[number-1]
        book = nbformat.read(temp/name,4)
        for old, new in edits:
            target = next(c for c in book.cells if c.cell_type == 'code' and old in c.source)
            target.source = target.source.replace(old, new)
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


def write_manifest():
    with (REFERENCE/'execution.csv').open() as stream:
        report=list(csv.DictReader(stream))
    assert len(report)==len(notebooks()) and {r['notebook'] for r in report}==set(notebooks())
    for row in report:
        assert row['result']=='passed' and sha256(source(row['notebook']).read_bytes()).hexdigest()==row['sha256']
    manifest = dict(core=core_books(), projects=[dict(project=i,title=p['title'],file='library/'+p['file'],state='implemented and executed',
                         dependencies=p['requires'],milestones=p['stages'],deliverable=p['deliverable'],
                         studies=['library/'+s['file'] for s in route() if s['project']==i]) for i,p in PROJECTS.items()],
                    coverage='library/reference/coverage-audit.csv',execution='library/reference/execution.csv',
                    limitations=['Independent subject-matter review outstanding',
                                 'See references.csv for access and bibliographic limitations',
                                 'Simulation only, no hardware or production tests',
                                 'DOM checks do not establish browser or frontend rendering fidelity'])
    (REFERENCE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')


def package():
    # Keep the reference material out of the main learner download.
    for library, filename, root in [(False, 'weekend-bank.zip', 'weekend-bank'),
                                    (True, 'reference-library.zip', 'reference-library')]:
        archive = COURSE/filename
        entries = {root + '/' + f.removeprefix('library/'): f for f in files()
                   if f.startswith('library/') == library}
        with ZipFile(archive, 'w') as z:
            for dest, name in entries.items():
                info = ZipInfo(dest)
                info.external_attr = 0o100644 << 16
                z.writestr(info,source(name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
        with ZipFile(archive) as z:
            assert not z.testzip() and set(z.namelist()) == set(entries)
            assert all(z.read(dest) == source(name).read_bytes() for dest, name in entries.items())
            count = sum(name.endswith('.ipynb') for name in z.namelist())
            assert count == (77 if library else 20)
            print(f'Verified {filename} with {count} notebooks and {len(entries)} total files')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--execute',action='store_true')
    parser.add_argument('--refresh-examples',action='store_true')
    parser.add_argument('--package',action='store_true')
    args=parser.parse_args()
    check_format()
    compare()
    books = links()
    if args.execute:
        execute(books,args.refresh_examples)
    if args.package:
        write_manifest()
        package()
