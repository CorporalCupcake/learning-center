"""Source-to-notebook audit. Search for the teaching text, not merely the lesson title."""
from collections import Counter, defaultdict
from html import unescape
import csv
import re

import nbformat as nb
from inventory import ROOT, OUT, REFERENCE, RESOURCES, read, route, write_csv
from studies import EDITS, PRODUCTS


def flatten(text):
    text = re.sub(r'!\[.*?\]\((?:\.\./)*resources/figures/[^)]+\)', '', text)
    text = re.sub(r'\]\((?:https?://|[a-z0-9_./-]+\.)(?:[^\s)]*)\)', '', text)
    text = re.sub(r'</?[a-zA-Z][\w:-]*(?:\s+[^>]*?)?/?>', '', text)
    for src,dst in [('²','2'),('π','pi'),('γ','gamma'),('β','beta'),('°','circ'),('µm','mum'),(r'\mu\mathrm{m}', 'mum')]:
        text = text.replace(src,dst)
    return ''.join(re.findall(r'\w', unescape(text))).casefold()


def compare():
    output = defaultdict(list)
    for study in route():
        for cell in nb.read(OUT/study["file"],4).cells:
            if 'lesson' in cell.metadata:
                output[cell.metadata.lesson].append(cell.source)
    topics = list(csv.DictReader((REFERENCE/'topics.csv').open()))
    counts = Counter(t['lesson'] for t in topics)
    diagnostics, report = [], []
    for r in csv.DictReader((REFERENCE/'lessons.csv').open()):
        key = r['lesson']
        doc = read(ROOT/r['source'])
        body = doc.article
        text = '\n'.join(output[key])
        bundle = text
        if int(r['lab']):
            lab = read(RESOURCES/'labs'/f'{key}.html')
            bundle += '\n'+lab.main.get_text(' ')
        for path in (RESOURCES/'figures').glob(key+'-*.svg'):
            bundle += '\n'+read(path).get_text(' ')
        material = flatten(bundle)
        for node in body.select('script,footer,nav,.tutor-draft,.done-btn,form button,form .feedback'):
            node.decompose()
        for node in body.select('p.meta'):
            if 'Lesson ' in node.text or 'Unit ' in node.text:
                node.decompose()
        for m in body.select('math'):
            m.replace_with(m.annotation.get_text())
        # All printed paragraphs, questions, derivations, examples, solutions, alternatives
        # and figure labels must survive together. Ignore punctuation and HTML attributes.
        seen = 0
        failures = 0
        for node in body.select('p, h2, h3, h4, tr, li, figcaption, pre, summary, fieldset label, svg text, .fig-title'):
            raw = node.get_text(' ',strip=True)
            if node.find_parent(class_='unit-map'):
                raw = raw.lstrip('123 ')
            for old,new in EDITS.get(key,{}).items():
                raw = raw.replace(old,new)
            norm = flatten(raw)
            if not norm:
                continue
            seen += 1
            if norm not in material:
                diagnostics.append((key,node.name,raw[:145]))
                failures += 1
        report.append(dict(lesson=key, destination=r['study'], stage=r['stage'],
                           blocks_checked=seen, unmatched=failures, indexed_objectives=counts[key],
                           worked_practice='present' if 'Compare your reasoning' in text else 'check',
                           lab=int(r['lab']), correction='documented' if key in EDITS or key in PRODUCTS or key=='A045' else '',
                           independent_subject_signoff='not performed'))
    write_csv('coverage-audit.csv',report)
    print('Source comparison',len(output),'lessons,',sum(r['blocks_checked'] for r in report),
          'text blocks,',len(diagnostics),'unmatched',Counter(d[1] for d in diagnostics))
    assert len(output)==len(report)==350
    if diagnostics:
        print(*diagnostics[:25],sep='\n')
        raise AssertionError('Inspect unmatched lesson material')


if __name__=='__main__':
    compare()
