import hashlib
import re
import nbformat as nb
from inventory import OUT


def md(text, **meta):
    return nb.v4.new_markdown_cell(text.strip(), metadata=meta)


def code(text, **meta):
    return nb.v4.new_code_cell(text.strip(), metadata=meta)


def save(name, cells):
    for i,cell in enumerate(cells):
        cell.id = hashlib.sha256(f'{name}-{i}-{cell.source}'.encode()).hexdigest()[:12]
    book = nb.v4.new_notebook(cells=cells,metadata=dict(
        kernelspec=dict(name='python3',display_name='Python 3',language='python'),
        language_info=dict(name='python')))
    nb.validate(book)
    nb.write(book,OUT/name)


def split_script(text):
    """A manuscript is ordinary Markdown with executable Python fences."""
    cells = []
    for i,part in enumerate(re.split(r'^```(?:python)?[ \t]*$',text,flags=re.M)):
        if part.strip():
            cells.append((code if i%2 else md)(part))
    return cells
