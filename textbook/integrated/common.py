import hashlib
from pathlib import Path
import posixpath
import re
import nbformat as nb
from inventory import COURSE


# Author all local links from the course root, then make them notebook-relative.
LOCAL_LINK = re.compile(r'(\]\(|href="|src=")((?:\d\d-[\w-]+/|resources/|README\.md)[^)"\s#]*)')


def md(text, **meta):
    return nb.v4.new_markdown_cell(text.strip(), metadata=meta)


def code(text, **meta):
    return nb.v4.new_code_cell(text.strip(), metadata=meta)


def save(name, cells):
    parent = Path(name).parent.as_posix()

    def relative(match):
        prefix, target = match.groups()
        return prefix + posixpath.relpath(target, parent)

    for i,cell in enumerate(cells):
        if cell.cell_type == 'markdown':
            cell.source = LOCAL_LINK.sub(relative, cell.source)
        cell.id = hashlib.sha256(f'{name}-{i}-{cell.source}'.encode()).hexdigest()[:12]
    book = nb.v4.new_notebook(cells=cells)
    if any(cell.cell_type == 'code' for cell in cells):
        book.metadata.update(
            kernelspec=dict(name='python3', display_name='Python 3', language='python'),
            language_info=dict(name='python'))
    nb.validate(book)
    (COURSE/name).parent.mkdir(parents=True, exist_ok=True)
    nb.write(book,COURSE/name)


def split_script(text):
    """A manuscript is ordinary Markdown with executable Python fences."""
    cells = []
    for i,part in enumerate(re.split(r'^```(?:python)?[ \t]*$',text,flags=re.M)):
        if i % 2:
            if part.strip():
                cells.append(code(part))
        else:
            # Only headings start a new reading cell. Keep paragraphs, tables and trees intact.
            cells.extend(md(section) for section in re.split(r'(?=^##+ )', part, flags=re.M)
                         if section.strip())
    return cells
