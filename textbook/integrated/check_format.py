"""Check notebook paragraphs and rendered Jupyter Markdown before packaging."""
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup
from nbconvert.filters.markdown import markdown2html


COURSE = Path(__file__).resolve().parents[2] / 'integrated'
CLASSIFIER = 'A classifier gives each case a'
TERMS = {'score', 'threshold', 'precision', 'recall', 'calibration'}
# A standalone bold label can be intentional. Check the surrounding prose too.
INLINE = re.compile(
    r'<(b|strong|em|i|sup|sub|code)>[^<]+</\1>|'
    r'\*\*[^*]+\*\*|__[^_]+__|`[^`]+`|\[[^\]]+\]\([^)]+\)'
)
UNFINISHED = re.compile(r'\b(?:a|an|the|and|or|of|with|to|by|in|for|is|are)$', re.I)
PUNCTUATION = re.compile(r'^[,;.:?)\]](?:\s|[.,;:)]|$)')


def paragraphs(book):
    """Keep adjacent Markdown cells together. Code and fenced examples break runs."""
    for number, cell in enumerate(book['cells'], 1):
        if cell['cell_type'] != 'markdown':
            yield number, ''
            continue
        source = ''.join(cell['source'])
        source = re.sub(r'^(```|~~~)[^\n]*\n.*?^\1[ \t]*$', '\n\n<pre>\n\n',
                        source, flags=re.M | re.S)
        for part in re.split(r'\n\s*\n', source):
            if part.strip():
                yield number, part.strip()


def issues(book):
    parts = [(0, ''), *paragraphs(book), (0, '')]
    for i in range(1, len(parts) - 1):
        number, current = parts[i]
        before, after = parts[i - 1][1], parts[i + 1][1]
        if PUNCTUATION.match(current):
            yield number, f'punctuation starts paragraph {current[:75]!r}'
        elif INLINE.fullmatch(current) and (
            re.match('[a-z]', after)
            or (not before.startswith('#') and UNFINISHED.search(before))
        ):
            yield number, f'isolated inline phrase {current[:75]!r}'


def rendered_checks(book, name, problems):
    """Find the A048 example and check for '*' being parsed as emphasis."""
    found = False
    for number, cell in enumerate(book['cells'], 1):
        if cell['cell_type'] != 'markdown':
            continue
        source = ''.join(cell['source'])
        lesson = cell.get('metadata', {}).get('lesson')
        html = markdown2html(source)
        if lesson != 'A048' and '<em>' not in html and '<i>' not in html:
            continue
        dom = BeautifulSoup(html, 'lxml')
        where = f'{name} cell {number}'
        # Examples of broken products include PD<em>LGD</em>EAD and t<em>p+f</em>(1-p).
        for tag in dom.find_all(['em', 'i']):
            left, right = str(tag.previous_sibling or ''), str(tag.next_sibling or '')
            if re.search(r'[\w)]$', left) and re.match(r'[\w(]', right):
                problems.append(f'{where} - unexpected italics between operands near {tag}')
        if lesson == 'A048':
            for paragraph in dom.find_all('p'):
                if not ' '.join(paragraph.get_text().split()).startswith(CLASSIFIER):
                    continue
                found = True
                bold = {t.get_text(strip=True) for t in paragraph.find_all(['b', 'strong'])}
                if not TERMS <= bold or paragraph.find('br'):
                    problems.append(f'{where} - keep all five bold classifier terms in one paragraph')
    return found


def notebooks(course):
    yield from course.glob('*.ipynb')
    library = course / 'library'
    for path in library.rglob('*.ipynb'):
        folders = path.relative_to(library).parts[:-1]
        if not any(d.startswith('.') or d in {'venv', 'learner', 'checkpoints'} for d in folders):
            yield path


def main():
    books = sorted(notebooks(COURSE))
    problems = []
    found = False
    for path in books:
        name = path.relative_to(COURSE)
        book = json.loads(path.read_text(encoding='utf-8'))
        for cell, reason in issues(book):
            problems.append(f'{name} cell {cell} - {reason}')
        if rendered_checks(book, name, problems):
            found = True
    if not found:
        problems.append('A048 - missing the classifier paragraph')
    if problems:
        raise SystemExit('\n'.join(problems + [f'{len(problems)} formatting problems']))
    print(f'Checked paragraphs and rendered Markdown in {len(books)} notebooks')


if __name__ == '__main__':
    main()
