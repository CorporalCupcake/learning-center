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
from inventory import COURSE, OUT, ROOT, PROJECTS, REFERENCE, RESOURCES, core_books, notebooks, route, write_csv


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
    portable = {'README.md', 'requirements.txt', 'pilot.py', *notebooks()}
    portable.update('library/'+name for name in names)
    return sorted(portable)


def links():
    books = {name:nbformat.read(COURSE/name,4) for name in notebooks()}
    assert len(books) == 83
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
        links.extend((name,link) for link in re.findall(r'\]\(([^)\s]+)\)',(COURSE/name).read_text()))
    for source in ('lessons','topics','coverage-audit'):
        # The CSV paths are relative to the library for the lookup notebook.
        with (REFERENCE/f'{source}.csv').open() as f:
            for row in csv.DictReader(f):
                links.append(('library/'+source,row.get('study') or row['destination']))
                if 'project' in row:
                    links.append(('library/'+source,row['project']))
    allowed=set(files())
    for name,href in links:
        part=urlsplit(href)
        if part.scheme:
            assert part.scheme in ('http','https'),href
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(part.path))) if part.path else name
        assert target in allowed and (COURSE/target).exists(), (name,target)
        if part.fragment:
            assert unquote(part.fragment) in titles[target],(name,href)
    assert figures=={p for p in allowed if p.endswith('.svg')}
    assert labs=={Path(p).stem for p in allowed if p.startswith('library/resources/labs/')}
    assert len(labs)==42
    for p in figures:
        el = ET.parse(COURSE/p).getroot()
        assert 'viewBox' in el.attrib and '#applied-' not in (COURSE/p).read_text()
    for name in ('deutsch.py','quantum_lab.py'):
        assert (RESOURCES/name).read_bytes()==(ROOT/'quantum-computing'/name).read_bytes()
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
            shutil.copyfile(COURSE/name,temp/name)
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
            report.append(dict(notebook=name,sha256=sha256((COURSE/name).read_bytes()).hexdigest(),
                               code_cells=len(codes),plots=plots,result='passed'))
            print(name, len(codes), 'cells,', plots, 'plots',flush=True)
        brief = (temp/'portfolio/decision-brief.md').read_text()
        assert brief.count('Result saved')==5 and 'Decision recorded' not in brief
        assert 'AED 2,500,000' in brief and 'Valid days for GPU | 4' in brief
        run = [json.loads((temp/f'portfolio/case-{i:02}.json').read_text())['metrics'] for i in range(1,6)]
        assert run[0]['stress_gap_aed']==2_500_000 and run[1]['model_hits']==6 and run[1]['morning_hits']==5
        assert run[2]['unsafe']==0 and run[2]['agent_supported']==3 and run[3]['hybrid_passes']==2
        assert run[4]['forecast_penalty_aed']==1500 and run[4]['forecast_short_days']==1
        shutil.rmtree(temp/'portfolio')
        # A learner can start at the final case using its explicit demonstration inputs.
        last = nbformat.read(COURSE/core_books()[-1],4)
        last.cells.append(nbformat.v4.new_code_cell('''assert not cash
from pilot import state
record(1, {"amount": 4}, note="My decision")
record(1, {"amount": 4})
assert state(result(1)) == "Decision recorded"
record(1, {"amount": 5})
assert result(1)["note"] == "My decision" and state(result(1)).startswith("Result changed")'''))
        NotebookClient(last,timeout=150,kernel_name='python3').execute(cwd=folder)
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


def write_manifest():
    with (REFERENCE/'execution.csv').open() as stream:
        report=list(csv.DictReader(stream))
    assert len(report)==83 and {r['notebook'] for r in report}==set(notebooks())
    for row in report:
        assert row['result']=='passed' and sha256((COURSE/row['notebook']).read_bytes()).hexdigest()==row['sha256']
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
    archive = COURSE/'weekend-bank.zip'
    with ZipFile(archive,'w') as z:
        for name in files():
            info = ZipInfo('weekend-bank/'+name)
            info.external_attr = 0o100644 << 16
            z.writestr(info,(COURSE/name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(archive) as z:
        assert not z.testzip()
        assert {x.removeprefix('weekend-bank/') for x in z.namelist()}==set(files())
        print('Verified portable archive',len(z.namelist()),'files')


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
