"""Publish each closing question, worked explanation and takeaway in the lesson HTML."""
import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'textbook' / 'tutoring'
COURSES = ('ai-machine-learning', 'quantum-computing', 'blockchain-crypto-stablecoins',
           'banking-treasury', 'project-management', 'public-health-epidemiology',
           'research', 'presentations')
REGION = re.compile(r'<!-- tutor -->.*?<!-- /tutor -->\n?', re.S)


def lessons(course):
    index = (ROOT / course / 'index.html').read_text()
    if course == 'ai-machine-learning':
        pattern = r'data-key="[^"]+" href="([^"]+)"'
    elif course == 'public-health-epidemiology':
        pattern = r'class="lec-title"><a href="(lectures/[^"]+\.html)"'
    else:
        pattern = r'<a href="([^"]+\.html)"><small>\d+</small>'
    pages = re.findall(pattern, index)
    if not pages or len(pages) != len(set(pages)):
        raise ValueError(f'Empty or duplicate outline entries in {course}')
    return pages


def distinct(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('Duplicate key in tutoring manuscript')
    return obj


def render(course, page, item):
    fields = {'question', 'answer', 'model'}
    if (set(item) != fields or any(not isinstance(v, str) or not v.strip() for v in item.values())):
        raise ValueError(f'Incomplete explanation for {course}/{page}')
    values = {key: escape(value.strip(), quote=False) for key, value in item.items()}
    return f'''<!-- tutor --><aside class="tutor" aria-label="Explain it in your own words">
<p class="tutor-prompt" id="tutor-question">{values['question']}</p>
<details class="tutor-draft"><summary>Write your explanation</summary>
<textarea rows="3" dir="auto" autocomplete="off" spellcheck="false" aria-labelledby="tutor-question" aria-describedby="tutor-note"></textarea>
<small id="tutor-note">For your own comparison. The site doesn’t save or grade this draft.</small></details>
<details class="tutor-answer"><summary>Compare your reasoning</summary><p>{values['answer']}</p></details>
<p class="tutor-model"><strong>Core idea</strong> {values['model']}</p>
</aside><!-- /tutor -->
'''


def publish(course, check=False):
    pages = lessons(course)
    items = json.loads((DATA / (course+'.json')).read_text(), object_pairs_hook=distinct)
    missing = set(pages) ^ set(items)
    if missing:
        raise ValueError(f'{course} has missing or unexpected keys: {sorted(missing)}')
    for key in ('question', 'model'):
        if len({item[key] for item in items.values()}) != len(items):
            raise ValueError(f'Repeated {key} in {course}')
    for page in pages:
        path = ROOT / course / page
        old = path.read_text()
        html = REGION.sub('', old)
        if '<!-- tutor -->' in html or '<!-- /tutor -->' in html:
            raise ValueError(f'Incomplete tutor region in {path}')
        anchors = ('<button class="done-btn"', '<section id="sources"',
                   '<details class="source-notes"', '<details><summary>Further reading', '<footer')
        pos = next(html.index(anchor) for anchor in anchors if anchor in html)
        # Some lessons continue past their references with a challenge or
        # additional chapters. Close the lesson after that teaching material.
        if any(marker in html[pos:] for marker in ('class="challenge"', 'class="part"', '<details open')):
            pos = html.index('<footer')
        new = html[:pos] + render(course, page, items[page]) + html[pos:]
        if new != old:
            if check:
                raise ValueError(f'Stale lesson ending in {path}. Run textbook/build_tutoring.py')
            path.write_text(new)
    return len(pages)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('subjects', nargs='*')
    args = parser.parse_args()
    for subject in args.subjects or COURSES:
        if subject not in COURSES:
            parser.error(f'Unknown course {subject}')
        print(subject, publish(subject, args.check), 'lesson endings')
