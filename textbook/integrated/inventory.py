"""Compile the reading plan from published lesson order, never from directory order."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import re

from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COURSE = ROOT / 'integrated'
OUT = HERE / 'library'
WORKSHOPS = json.loads((COURSE/'resources/workshops.json').read_text())
RESOURCES = OUT / 'resources'
REFERENCE = OUT / 'reference'
PROJECTS = {n: dict(slug=p[0], title=p[1], requires=p[2], deliverable=p[3], stages=p[4],
                    file=f'projects/{n:02}-{p[0]}.ipynb')
            for n,p in enumerate(json.loads((RESOURCES/'projects.json').read_text()), 1)}
FOLDERS = dict(A='ai-machine-learning', B='banking-treasury', Q='quantum-computing')


def read(path):
    return BeautifulSoup(path.read_text(), 'lxml')


def clean(element):
    return ' '.join(element.get_text(' ',strip=True).split()) if element else ''


def write_csv(name, rows):
    REFERENCE.mkdir(exist_ok=True)
    with (REFERENCE/name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def route():
    studies = []
    for i,line in enumerate((HERE/'route.txt').read_text().splitlines(),1):
        step, items, title, prompt, answer, slug = line.split('|')
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug), slug
        project, stage = map(int,step.split('.'))
        keys = []
        for item in items.split():
            limits = list(map(int,item[1:].split('-')))
            keys.extend(f'{item[0]}{n:03}' for n in range(limits[0],limits[-1]+1))
        folder = Path(PROJECTS[project]['file']).stem
        studies.append(dict(number=f'{i:02}',file=f'studies/{folder}/{i:02}-{slug}.ipynb', step=step, keys=keys, title=title,
                            prompt=prompt, answer=answer, project=project, stage=stage))
    return studies


def core_books():
    names = [f"{p['folder']}/{slug}.ipynb" for p in WORKSHOPS for slug, *_ in p["workshops"]]
    assert len(WORKSHOPS) == 5 and all(len(p['workshops']) == 4 for p in WORKSHOPS)
    assert all(Path(name).name.startswith(f"{i:02}-") for i, name in enumerate(names, 1))
    assert {Path(name).stem for name in names} == {p.stem for p in (HERE/'core').glob('*.md')}
    return names


def source(name):
    if name.startswith('library/'):
        return HERE / name
    return COURSE / name


def notebooks():
    library = ['00-start.ipynb', *(p['file'] for p in PROJECTS.values()),
            *(s['file'] for s in route())]
    return core_books() + ['library/'+name for name in library]


def inventory():
    studies = route()
    by_key = {k:s for s in studies for k in s['keys']}
    assert sum(len(s['keys']) for s in studies) == len(by_key), 'Repeated lesson'
    lessons, index, notes, units = {}, [], [], []
    for prefix, folder in FOLDERS.items():
        doc = read(ROOT/folder/'index.html')
        for u in doc.select('[id^=unit-]'):
            units.append(dict(course=folder, unit=u['id'], title=clean(u.select_one('summary strong,h2')), purpose=clean(u.find('p')),
                              route=' '.join(clean(x) for x in u.select('ol li'))))
        for i,link in enumerate(doc.select('a[data-key]' if prefix=='A' else 'a:has(>small)'),1):
            key = f'{prefix}{i:03}'
            path = Path(folder)/link['href']
            s = by_key[key]
            doc = read(ROOT/path)
            a = doc.article
            assert a.select_one('.tutor-answer')
            headings = [clean(h) for h in a.select('h2,h3,h4')]
            anchor = s['file']+'#'+key
            title = clean(doc.h1)
            unit = clean(doc.select_one('.lesson-title a,.meta')).split('/')[0].strip()
            lessons[key] = dict(path=path,study=s,anchor=anchor,title=title,unit=unit,
                                words=len(clean(a).split()),sha=hashlib.sha256((ROOT/path).read_bytes()).hexdigest())
            index.append(dict(lesson=key,unit=unit,question=title,source=path,
                    outline=clean(link.select_one('.entry-summary')),objective=clean(a.select_one('.tutor-model')).removeprefix('Core idea '),
                    goals=clean(a.select_one('.objectives')).removeprefix('Background and learning goals '),
                    reasoning_and_methods=' • '.join(headings),
                    transfer_check=clean(a.select_one('.tutor-prompt')),
                    application=PROJECTS[s['project']]['stages'][s['stage']-1],
                    stage=s['step'], project=PROJECTS[s['project']]['file'], study=anchor,
                    tables=len(a.select('table')), figures=len(a.select('figure')), diagrams=len(a.select('svg')),
                    lab=int(bool(a.select_one('div.lab,.experiment') or doc.select_one('script:not([src])'))),
                    examples_in_pre=len(a.select('pre')), worked_panels=len(a.select('details:not(.tutor-draft)')),
                    derivations_mathml=len(a.select('math')), source_sha256=lessons[key]['sha']))
            for node in a.select('a[href^="http"]'):
                notes.append((key,clean(node),node['href']))
    assert set(lessons)==by_key.keys(), by_key.keys()-set(lessons)
    assert Counter(k[0] for k in lessons)==dict(A=203,B=62,Q=85)
    write_csv('lessons.csv',index)
    write_csv('units.csv',units)
    lookup = {str(d['path']):k for k,d in lessons.items()}
    transfers = json.loads((ROOT/'textbook/transfers.json').read_text())
    topics = []
    with (ROOT/'textbook/ai-machine-learning/topic-index.csv').open() as f:
        for r in csv.DictReader(f):
            name = 'reference-'+Path(r['Original manuscript']).stem+'.html'
            path = transfers.get(name, FOLDERS['A']+'/'+name)
            if path.startswith('project-management/'):
                continue
            key = lookup[path]
            sec = 'section-'+r['Section line']
            assert f'id="{sec}"' in (ROOT/path).read_text()
            topics.append(dict(id=r['Original ID'],concept=r['Topic'],section=r['Original section'],
                               lesson=key,source=path+'#'+sec,study=lessons[key]['anchor']+'-'+sec))
    assert len({t['id'] for t in topics if t['lesson'][0]=='A'})==1093
    write_csv('topics.csv',topics)
    print(len(lessons),'lessons,',len(topics),'indexed topics,',len(studies),'studies,',
          sum(r['lab'] for r in index),'interactive examples')
    return studies, lessons, notes


if __name__ == '__main__':
    studies, lessons, notes = inventory()
    print('Longest studies',sorted((sum(lessons[k]['words'] for k in s['keys']),s['file'])
                                   for s in studies)[-8:])
