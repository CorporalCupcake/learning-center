"""Check notebook paragraphs and rendered Jupyter Markdown before packaging."""
import json
import re

from bs4 import BeautifulSoup
from nbconvert.filters.markdown import markdown2html

from inventory import COURSE, notebooks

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
    """Detect split prose and multiplication signs interpreted as emphasis."""
    for number, cell in enumerate(book['cells'], 1):
        if cell['cell_type'] != 'markdown':
            continue
        source = ''.join(cell['source'])
        dom = BeautifulSoup(markdown2html(source), 'lxml')
        where = f'{name} cell {number}'
        for paragraph in dom.find_all('p'):
            if PUNCTUATION.match(paragraph.get_text().strip()):
                problems.append(f'{where} - punctuation starts a rendered paragraph')
        # Examples of broken products include PD<em>LGD</em>EAD and t<em>p+f</em>(1-p).
        for tag in dom.find_all(['em', 'i']):
            left, right = str(tag.previous_sibling or ''), str(tag.next_sibling or '')
            if re.search(r'[\w)]$', left) and re.match(r'[\w(]', right):
                problems.append(f'{where} - unexpected italics between operands near {tag}')


def main():
    books = notebooks()
    problems = []
    for name in books:
        book = json.loads((COURSE/name).read_text(encoding='utf-8'))
        for cell, reason in issues(book):
            problems.append(f'{name} cell {cell} - {reason}')
        rendered_checks(book, name, problems)
    if problems:
        raise SystemExit('\n'.join(problems + [f'{len(problems)} formatting problems']))
    print(f'Checked paragraphs and rendered Markdown in {len(books)} notebooks')


if __name__ == '__main__':
    main()
