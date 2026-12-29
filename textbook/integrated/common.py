import hashlib
from pathlib import Path
import posixpath
import re
import nbformat as nb
from inventory import OUT


# Author all local links from the course root, then make them notebook-relative.
LOCAL_LINK = re.compile(r'(\]\(|href="|src=")((?:\d\d-[\w-]+/|projects/|studies/|reference/|resources/|00-start\.ipynb|README\.md)[^)"\s#]*)')
LOCAL_IMPORT = re.compile(r'^(?:from|import) (?:desk|deutsch|quantum_lab)\b', re.M)
SETUP = '''# Find the course tools from the notebook folder or the repository root.
from pathlib import Path
import sys

here = Path.cwd()
for folder in (here, *here.parents, here / "library", here / "integrated" / "library"):
    tools = folder / "resources"
    if (tools / "desk.py").is_file():
        if str(tools) not in sys.path:
            sys.path.insert(0, str(tools))
        break
else:
    raise FileNotFoundError("Open the complete course with its resources folder.")
'''


def md(text, **meta):
    return nb.v4.new_markdown_cell(text.strip(), metadata=meta)


def code(text, **meta):
    return nb.v4.new_code_cell(text.strip(), metadata=meta)


def save(name, cells, folder=OUT):
    parent = Path(name).parent.as_posix()

    def relative(match):
        prefix, target = match.groups()
        return prefix + posixpath.relpath(target, parent)

    # Keep setup in one collapsible cell and only where imports need it.
    if any(c.cell_type == 'code' and LOCAL_IMPORT.search(c.source) for c in cells):
        if name == '00-start.ipynb':
            first = next(i for i,c in enumerate(cells) if c.cell_type == 'code')
        else:
            first = 1
            cells[0].source += '\n\n**Setup** · Run the next cell once per kernel to load the shared course tools.'
        cells.insert(first, code(SETUP, jupyter={'source_hidden': True}, tags=['setup']))
    for i,cell in enumerate(cells):
        if cell.cell_type == 'markdown':
            cell.source = LOCAL_LINK.sub(relative, cell.source)
        cell.id = hashlib.sha256(f'{name}-{i}-{cell.source}'.encode()).hexdigest()[:12]
    book = nb.v4.new_notebook(cells=cells,metadata=dict(
        kernelspec=dict(name='python3',display_name='Python 3',language='python'),
        language_info=dict(name='python')))
    nb.validate(book)
    (folder/name).parent.mkdir(parents=True, exist_ok=True)
    nb.write(book,folder/name)


def split_script(text):
    """A manuscript is ordinary Markdown with executable Python fences."""
    cells = []
    for i,part in enumerate(re.split(r'^```(?:python)?[ \t]*$',text,flags=re.M)):
        if part.strip():
            cells.append((code if i%2 else md)(part))
    return cells
