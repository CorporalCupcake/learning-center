"""Check the generated lessons, practice questions, labs and extracted analysis kit."""
import csv
import re
import subprocess
import sys
import tempfile
import zipfile
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COURSE = ROOT / 'courses/research'
outline = (COURSE / 'index.html').read_text()
order = re.findall(r'<a href="([^"]+\.html)"><small>\d+</small>', outline)
assert len(order) == len(set(order)) == 40
assert len(re.findall(r'<section id="unit-\d+">', outline)) == 10
assert (COURSE / 'prompts.md').read_text().count('## ') == 40
questions = [row.split('|') for row in Path(__file__).with_name('checks.txt').read_text().splitlines()]
assert [row[0] + '.html' for row in questions] == order
labs = []
navigation = ['index.html'] + order + ['model.html']
for n, name in enumerate(order, 1):
    html = (COURSE / name).read_text()
    assert f'rel="prev" href="{navigation[n-1]}"' in html
    assert f'rel="next" href="{navigation[n+1]}"' in html
    assert f'class="note" data-key="{Path(name).stem}"' in html
    assert html.count('class="trace"') == html.count('class="walkthrough"') == 1
    assert html.count('name="reason"') == 2
    assert '<ul class="sources"><li><a href="https://' in html
    key, scene, answer, question, right, wrong, why = questions[n-1]
    [panel] = re.findall(r'<section class="trace".*?</section>', html, re.S)
    [reason] = re.findall(r'data-reason="([01])" data-kind="number"', panel)
    options = re.findall(r'name="reason" value="[01]"><span>(.*?)</span>', panel)
    assert unescape(options[int(reason)]) == right, name
    assert unescape(options[1-int(reason)]) == wrong, name
    assert re.fullmatch(r'-?\d+(?:\.\d+)?', answer), name
    assert re.findall(r'<samp>(.*?)</samp>', panel) == [answer], name
    assert all(part in unescape(panel) for part in (scene, question, why)), name
    if 'class="lab"' in html:
        assert f'data-lab="{key}"' in html
        labs.append(key)
assert labs == ['screening', 'cause', 'bias', 'measures', 'value', 'figures', 'impact']

with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(COURSE / 'research-kit.zip') as kit:
    dest = Path(tmp)
    files = [COURSE / 'prompts.md'] + list((COURSE / 'kit').glob('*.*'))
    assert sorted(kit.namelist()) == sorted(p.name for p in files if not p.name.startswith('.'))
    for path in files:
        if path.name.startswith('.'):
            continue
        data = kit.read(path.name)
        assert data == path.read_bytes()
        (dest / path.name).write_bytes(data)
        if path.suffix == '.csv':
            head, *rows = csv.reader(data.decode().splitlines())
            assert rows and all(len(row) == len(head) for row in rows), path
    cmd = [sys.executable, '-I', '-S', 'analyse.py']
    results = dest / 'results.csv'
    results.unlink()
    report = subprocess.check_output(cmd, cwd=tmp, text=True, timeout=5)
    assert 'mean 2.5, SD 1' in report
    assert results.read_text().splitlines()[1:] == [
        'template,12,120,0,120,0', 'assisted,12,90,32,122,2']
    for file, old, new, error in [
        ('corrections.csv', 'R10,20', 'R99,20', 'Unmatched IDs'),
        ('raw.csv', 'R04,EN', 'R05,EN', 'Investigate duplicate R05'),
        ('corrections.csv', 'R05,12', 'R05,13', 'Conflicting time for R05'),
        ('corrections.csv', 'R10,20', 'R10,0', 'Check repair for R10'),
    ]:
        original = (dest / file).read_text()
        assert old in original
        (dest / file).write_text(original.replace(old, new, 1))
        results.unlink(missing_ok=True)
        test = subprocess.run(cmd, cwd=tmp, timeout=5, capture_output=True, text=True)
        assert test.returncode != 0 and error in test.stderr and not results.exists(), file
        (dest / file).write_text(original)
print(f'Checked {len(order)} lessons, {len(questions)} questions, {len(labs)} labs, kit contents, totals and invalid inputs.')
