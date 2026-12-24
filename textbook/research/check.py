"""Check the generated lessons and run trusted Python examples and the extracted kit."""
import csv
import re
import subprocess
import sys
import tempfile
import zipfile
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COURSE = ROOT / 'research'
outline = (COURSE / 'index.html').read_text()
order = re.findall(r'<a href="([^"]+\.html)"><small>\d+</small>', outline)
assert len(order) == len(set(order)) == 40
assert len(re.findall(r'<section id="unit-\d+">', outline)) == 10
assert (COURSE / 'prompts.md').read_text().count('## ') == 40
exercises = 0
navigation = ['index.html'] + order + ['model.html']
for n, name in enumerate(order, 1):
    html = (COURSE / name).read_text()
    assert f'rel="prev" href="{navigation[n-1]}"' in html
    assert f'rel="next" href="{navigation[n+1]}"' in html
    assert f'class="note" data-key="{Path(name).stem}"' in html
    assert html.count('class="trace"') == html.count('class="walkthrough"') == 1
    assert html.count('name="reason"') == 2
    assert '<ul class="sources"><li><a href="https://' in html
    [expected] = re.findall(r'<samp>(.*?)</samp>', html)
    snippets = re.findall(r'<code class="language-python">(.*?)</code>', html, re.S)
    if snippets:
        [snippet] = snippets
        actual = subprocess.check_output(
            [sys.executable, '-I', '-S', '-c', unescape(snippet)], text=True, timeout=5
        ).strip()
        assert actual == expected, name
        exercises += 1
    else:
        float(expected)
assert exercises == 19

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
    for file, old, new in [('corrections.csv', 'R10,20', 'R99,20'),
                           ('raw.csv', 'R04,EN', 'R05,EN'),
                           ('corrections.csv', 'R05,12', 'R05,13')]:
        original = (dest / file).read_text()
        (dest / file).write_text(original.replace(old, new, 1))
        results.unlink(missing_ok=True)
        test = subprocess.run(cmd, cwd=tmp, timeout=5, capture_output=True)
        assert test.returncode != 0 and not results.exists(), file
        (dest / file).write_text(original)
print(f'Checked {len(order)} lessons, {exercises} Python outputs, kit contents, totals and invalid inputs.')
