"""Verify structure, run in a disposable copy and package only distribution files."""
import argparse
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import nbformat
from nbclient import NotebookClient

from compare import compare
from inventory import OUT, ROOT, PROJECTS, read, route, write_csv


def files():
    names = {'desk.py', 'quantum_lab.py', 'deutsch.py', 'requirements.txt',
             'projects.json', 'README.md', 'AUDIT.md', 'manifest.json'}
    names.update(f.name for f in OUT.glob('*.csv'))
    names.update(['00-start.ipynb', *(p['file'] for p in PROJECTS.values()),
                  *(s['file'] for s in route())])
    for folder,pattern in [('labs','*.html'), ('figures','*.svg'), ('data','*.csv')]:
        names.update(str(p.relative_to(OUT)) for p in (OUT/folder).glob(pattern))
    names.update(f'examples/{i:02}.json' for i in PROJECTS)
    names.add('examples/brief.md')
    return sorted(names)


def links():
    books = {p.name:nbformat.read(p,4) for p in OUT.glob('*.ipynb')}
    assert len(books) == 77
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
            figures.update(re.findall(r'figures/[\w-]+\.svg',src))
            if 'lesson' in cell.metadata:
                lessonids.add(cell.metadata.lesson)
        titles[name]=set(anchors)
        assert len(titles[name])==len(anchors),name
    assert len(lessonids)==350
    for name in ['README.md','AUDIT.md']:
        links.extend((name,link) for link in re.findall(r'\]\(([^)\s]+)\)',(OUT/name).read_text()))
    for source in ('lessons','topics','coverage-audit'):
        with (OUT/f'{source}.csv').open() as f:
            for row in csv.DictReader(f):
                links.append((source,row.get('study') or row['destination']))
    allowed=set(files())
    for name,href in links:
        part=urlsplit(href)
        if part.scheme:
            assert part.scheme in ('http','https'),href
            continue
        target = unquote(part.path) or name
        assert target in allowed and (OUT/target).exists(), (name,target)
        if part.fragment:
            assert unquote(part.fragment) in titles[target],(name,href)
    assert figures=={p for p in allowed if p.endswith('.svg')}
    assert labs=={Path(p).stem for p in allowed if p.startswith('labs/')}
    assert len(labs)==42
    for p in figures:
        el = ET.parse(OUT/p).getroot()
        assert 'viewBox' in el.attrib and '#applied-' not in (OUT/p).read_text()
    for name in ('deutsch.py','quantum_lab.py'):
        assert (OUT/name).read_bytes()==(ROOT/'quantum-computing'/name).read_bytes()
    for p in (OUT/'data').glob('*.csv'):
        assert p.read_bytes()==(ROOT/'banking-treasury/practice'/p.name).read_bytes()
    print(f'Checked {len(books)} notebooks, {len(links)} links and map entries, {len(figures)} diagrams and {len(labs)} controls')
    return books


def execute(books, refresh):
    os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                      PYDEVD_DISABLE_FILE_VALIDATION='1', PYTHONDONTWRITEBYTECODE='1')
    with TemporaryDirectory() as folder:
        temp = Path(folder)
        for name in files():
            if name=='manifest.json':
                continue
            (temp/name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(OUT/name,temp/name)
        report = []
        for name,book in sorted(books.items()):
            # Every new client starts a fresh kernel. Only explicit on-disk results transfer.
            client = NotebookClient(book,timeout=150,kernel_name='python3',record_timing=False)
            client.execute(cwd=folder)
            codes = [c for c in book.cells if c.cell_type=='code']
            assert all(c.execution_count is not None for c in codes)
            for c in codes:
                for o in c.outputs:
                    if o.output_type=='stream' and o.name=='stderr':
                        raise AssertionError((name,o.text))
            plots = sum('image/png' in o.get('data',{}) for c in codes for o in c.outputs)
            report.append(dict(notebook=name,sha256=sha256((OUT/name).read_bytes()).hexdigest(),
                               code_cells=len(codes),plots=plots,result='passed'))
            print(name, len(codes), 'cells,', plots, 'plots',flush=True)
        dest = temp/'portfolio'
        assert not list(dest.glob('*.txt')), 'Run All must never claim learner evidence'
        assert json.loads((dest/'08.json').read_text())['metrics']['days']==299
        assert json.loads((dest/'01.json').read_text())['metrics']['late_aed']==6500000
        assert len(json.loads((dest/'replay.json').read_text())['files'])>=7
        assert 'local result files' in (dest/'brief.md').read_text()
        for p in list(dest.glob('[0-9][0-9].json'))+[dest/'brief.md']:
            if refresh:
                shutil.copyfile(p, OUT/'examples'/p.name)
        # Verify the cold-start path and both writing and retaining a personal milestone.
        shutil.rmtree(dest)
        cap = nbformat.read(OUT/PROJECTS[8]['file'],4)
        cap.cells.append(nbformat.v4.new_code_cell('''from desk import checkpoint, PORTFOLIO
checkpoint("1.1", "Independent explanation")
checkpoint("1.1")
assert (PORTFOLIO/"1.1.txt").read_text().strip()=="Independent explanation"'''))
        NotebookClient(cap,timeout=150,kernel_name='python3').execute(cwd=folder)
        assert 'includes example results' in (dest/'brief.md').read_text()
        write_csv('execution.csv',report)
        print('Executed',len(books),'notebooks and',sum(r['code_cells'] for r in report),'code cells')
        print('Capstone passed with both local results and labelled worked examples.')


def write_manifest():
    with (OUT/'execution.csv').open() as stream:
        report=list(csv.DictReader(stream))
    assert len(report)==77
    for row in report:
        assert row['result']=='passed' and sha256((OUT/row['notebook']).read_bytes()).hexdigest()==row['sha256']
    manifest = dict(projects=[dict(project=i,title=p['title'],file=p['file'],state='implemented and executed',
                         dependencies=p['requires'],milestones=p['stages'],deliverable=p['deliverable'],
                         studies=[s['file'] for s in route() if s['project']==i]) for i,p in PROJECTS.items()],
                    coverage='coverage-audit.csv',execution='execution.csv',
                    limitations=['Independent subject-matter review outstanding',
                                 'See references.csv for access and bibliographic limitations',
                                 'Simulation only, no hardware or production tests',
                                 'DOM checks do not establish browser or frontend rendering fidelity'])
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')


def package():
    archive = OUT/'weekend-bank.zip'
    with ZipFile(archive,'w') as z:
        for name in files():
            info = ZipInfo('weekend-bank/'+name)
            info.external_attr = 0o100644 << 16
            z.writestr(info,(OUT/name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=9)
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
    compare()
    if args.execute:
        execute({p.name:nbformat.read(p,4) for p in OUT.glob('*.ipynb')},args.refresh_examples)
    if args.package:
        write_manifest()
    links()
    if args.package:
        package()
