from html import escape

from common import code, md, save, split_script
from inventory import HERE, WORKSHOPS, ARCHIVE, WEB, notebooks


SETUP = '''from pathlib import Path
import sys

here = Path.cwd()
for base in (here, *here.parents, here / "integrated"):
    tools = base / "resources"
    if (tools / "workshops.json").is_file() and (tools / "pilot.py").is_file():
        if str(tools) not in sys.path:
            sys.path.insert(0, str(tools))
        break
else:
    raise FileNotFoundError("Open the extracted course with its resources folder.")
from pilot import dashboard, record'''


def optional_reading(example):
    links = ''.join(f'<li><a href="{WEB}{path}">{escape(topic)}</a></li>'
                    for path, topic in example['lessons'].items())
    archive = (f'<p>Archived worked example · '
               f'<a href="{ARCHIVE}{example["path"]}">{escape(example["title"])}</a></p>'
               if 'path' in example else '')
    return ('<details><summary>Optional · Revisit a question in the original web lessons</summary>'
            '<p>Choose one link if it helps you explain your decision. Otherwise move on.</p>'
            f'<ul>{links}</ul>{archive}</details>')


def core():
    files = notebooks()
    entries = [(p, step, item) for p in WORKSHOPS for step, item in enumerate(p['workshops'], 1)]
    for n, (project, step, (slug, _, example)) in enumerate(entries, 1):
        name = files[n-1]
        parts = len(project['workshops'])
        text = (HERE/'core'/(slug+'.md')).read_text()
        heading, body = text.strip().split('\n', 1)
        assert heading.startswith('# ') and '**Move on when**' in body, name
        body, model = body.split('**Mental model.**')
        assert model.strip() and '\n' not in model.strip(), name
        nav = ['[Course guide](README.md)']
        if n > 1:
            nav.insert(0, f'[← {n-1:02} · Previous]({files[n-2]})')
        if n < len(files):
            nav.append(f'[{n+1:02} · Next →]({files[n]})')
        nav = ' · '.join(nav)
        roadmap = []
        for prefix, label, _ in project['workshops']:
            i = int(prefix[:2])
            link = f'{i:02} · {label}'
            roadmap.append(f'**{link}**' if i == n else f'[{link}]({files[i-1]})')
        intro = (f'{nav}\n\n{heading}\n\n**{project["title"]}** · Workshop {n:02} of {len(files)} · '
                 f'Part {step} of {parts}\n\n')
        if step == 1:
            intro += project["decision"] + '\n\n' + '\n'.join('- '+x for x in roadmap) + '\n\n'
        if project.get('mode') == 'reading':
            intro += ('**Reading case.** Predict what happens next, then compare your reasoning with the '
                      'worked example. The extra questions are optional.')
            cells = [md(intro), *split_script(body)]
            assert all(c.cell_type == 'markdown' for c in cells), name
        else:
            if n == 3:
                intro += ('**First hands-on workshop.** Follow the [course guide](README.md) to open this '
                          'notebook in Jupyter. Predict the result, run the example and change one input. '
                          'If a detail takes 15 minutes, use the worked check and move on once you can '
                          'explain what changed.\n\n')
            intro += 'Run the setup cell below once per kernel.'
            setup = SETUP + ('\ndashboard()' if step == 1 else '')
            cells = [md(intro), code(setup, jupyter={'source_hidden': True}, tags=['setup'])]
            cells.extend(split_script(body))
            cells.append(md('**Save your decision.** Type your reasoning in the empty quotes. A blank rerun keeps your previous note.'))
            cells.append(code(f'record({n}, metrics, note="")' + ('\ndashboard()' if step == parts else '')))
        cells.append(md(f'{optional_reading(example)}\n\n{nav}\n\n**Mental model.** {model.strip()}'))
        save(name, cells)


if __name__ == '__main__':
    core()
