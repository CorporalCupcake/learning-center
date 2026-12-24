"""Validate the course, editable deck, notes, timing, and packaged materials."""
import csv
import re
from xml.etree import ElementTree
from zipfile import ZipFile
from deck import OUT, slides, layout

outline = (OUT/'index.html').read_text()
pages = re.findall(r'<a href="([^"]+\.html)"><small>\d+</small>', outline)
assert len(pages) == len(set(pages)) == 32
assert len(re.findall(r'id="unit-\d+"',outline)) == 8
assert (OUT/'kit/workbook.md').read_text().count('## ') == len(pages)
order = ['index.html', *pages, 'rehearse.html']
for i, page in enumerate(pages, 1):
    doc = (OUT/page).read_text()
    assert f'href="{order[i-1]}" rel="prev"' in doc
    assert f'href="{order[i+1]}" rel="next"' in doc
    assert doc.count('data-answer="0"') == doc.count('data-answer="1"') == 1
    assert 'data-key="'+page[:-5]+'"' in doc
    assert '<ul class="sources"><li>' in doc
assert sum(s.get('time',0) for s in slides) == 300
assert (OUT/'rehearse.html').read_text().count('class="sheet"') == len(slides) == 8
with ZipFile(OUT/'kit/briefing.pptx') as ppt:
    assert ppt.testzip() is None
    for n, s in enumerate(slides, 1):
        slide = ElementTree.fromstring(ppt.read(f'ppt/slides/slide{n}.xml'))
        notes = ElementTree.fromstring(ppt.read(f'ppt/notesSlides/notesSlide{n}.xml'))
        assert s['notes'] in ''.join(notes.itertext())
        labels = [node.text for node in slide.findall('.//{*}t')]
        for x,y,w,h,_,label,_,_ in layout(n)[1]:
            assert x >= 0 and y >= 0 and x+w <= 960 and y+h <= 540
            assert not label or label in labels, (n,label)
assert len(re.findall(rb'/Type\s*/Page\b',(OUT/'kit/briefing.pdf').read_bytes())) == 8
with ZipFile(OUT/'presentation-kit.zip') as kit:
    assert set(kit.namelist()) == {p.name for p in (OUT/'kit').iterdir() if not p.name.startswith('.')}
    for name in kit.namelist():
        assert kit.read(name) == (OUT/'kit'/name).read_bytes()
        if name.endswith('.csv'):
            head,*rows = csv.reader(kit.read(name).decode().splitlines())
            assert all(len(row) == len(head) for row in rows)
            if name == 'storyboard.csv':
                assert [int(row[-1]) for row in rows] == [s['time'] for s in slides[:6]]
print('Verified 32 lessons, 8 slides, speaker notes, 300 seconds of cues, PDF and kit.')
