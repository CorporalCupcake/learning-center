from common import code, md, save, split_script
from inventory import COURSE, HERE, PROJECTS, WORKSHOPS, core_books, route
import sys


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


def core():
    files = core_books()
    studies = route()
    for n, name in enumerate(files, 1):
        project = WORKSHOPS[(n-1)//4]
        step = (n-1)%4+1
        slug, title, deep = project['workshops'][step-1]
        text = (HERE/'core'/(slug+'.md')).read_text()
        heading, body = text.strip().split('\n', 1)
        assert heading.startswith('# ') and '**Move on when**' in body, name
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
        intro = (f'{nav}\n\n{heading}\n\n**{project["title"]}** · Workshop {n:02} of 20 · '
                 f'Part {step} of 4\n\n')
        if step == 1:
            intro += (f'{project["decision"]} The four workshops build your '
                      f'**{project["output"].lower()}**.\n\n' + '\n'.join('- '+x for x in roadmap) + '\n\n')
        if n == 1:
            intro += ('Predict first, run the example, then change one assumption yourself. If you spend '
                      '15 minutes on a detail, open the worked check and try one new input. Once you can '
                      'explain why the decision changed, move on. Save other questions for later.\n\n')
        intro += 'Run the setup cell below once per kernel.'
        setup = SETUP + ('\ndashboard()' if step == 1 else '')
        cells = [md(intro), code(setup, jupyter={'source_hidden': True}, tags=['setup'])]
        cells.extend(split_script(body))
        cells.append(md('**Save your decision.** Type your reasoning in the empty quotes. A blank rerun keeps your previous note.'))
        cells.append(code(f'record({n}, metrics, note="")' + ('\ndashboard()' if step == 4 else '')))
        study = studies[deep-1]
        extra = 'https://github.com/CorporalCupcake/learning-center/blob/main/textbook/integrated/library/' + study['file']
        cells.append(md(f'{nav}\n\n<details><summary>One optional worked example</summary>'
                        f'<p><a href="{extra}">{study["title"]}</a> · Online reference. '
                        'Continue directly to the next decision if you met the checkpoint.</p></details>'))
        save(name, cells, folder=COURSE)


def build(n):
    p = PROJECTS[n]
    opening,*parts = (HERE/p['file']).with_suffix('.md').read_text().split('\n@@\n')
    assert len(parts)==3
    nav = ['[Course and progress](00-start.ipynb)']
    if n>1:
        nav.insert(0, f'[← Project {n-1}]({PROJECTS[n-1]["file"]})')
    if n<8:
        nav.append(f'[Project {n+1} →]({PROJECTS[n+1]["file"]})')
    nav = ' · '.join(nav)
    requires = ', '.join(f'[{i} · {PROJECTS[i]["title"]}]({PROJECTS[i]["file"]})'
                         for i in p['requires']) or 'None. Bring a working Python kernel.'
    roadmap = '\n'.join(f'{i}. [{stage}](#stage-{i})' for i,stage in enumerate(p['stages'],1))
    cells = [md(f'{nav}\n\n# {n} · {p["title"]}\n\n{opening.strip()}\n\n'
                f'**Deliverable** · {p["deliverable"]}\n\n**Builds on** · {requires}\n\n{roadmap}\n\n'
                'The first study at each stage supplies the reasoning for the task. Use the other studies to deepen or revisit it. '
                'At each checkpoint, put your own explanation between the quotes and run the cell. A blank note only displays progress.')]
    for i,(stage,part) in enumerate(zip(p['stages'],parts),1):
        step=f'{n}.{i}'
        studies=[s for s in route() if s['step']==step]
        assert studies
        links = '\n'.join(f'- [{s["number"]} · {s["title"]}]({s["file"]})' for s in studies)
        cells.append(md(f'<a id="stage-{i}"></a>\n\n## {step} · {stage}\n\n'
                        f'**Study at this stage**\n\n{links}'))
        cells.extend(split_script(part))
        cells.append(md(f'**Record {step}** · {studies[-1]["prompt"]} [Compare after writing]({studies[-1]["file"]}#review)'))
        cells.append(code(f'from desk import checkpoint\ncheckpoint("{step}", note="")'))
    cells.append(md(nav))
    save(p['file'], cells)


def start():
    opening, tracker, orientation = (HERE/'start.md').read_text().split('\n@@\n')
    table = ['## Choose the decision', '',
             '| Project | Builds on | What you take to the next meeting |',
             '|---|---|---|']
    for i, p in PROJECTS.items():
        deps = ', '.join(map(str, p['requires'])) or 'Start'
        table.append(f'| [{i} · {p["title"]}]({p["file"]}) | {deps} | {p["deliverable"]} |')
    cells = [md(opening),md('\n'.join(table))] + split_script(tracker) + split_script(orientation)
    save('00-start.ipynb',cells)


if __name__=='__main__':
    core()
    start()
    for n in map(int,sys.argv[1:] or range(1,9)):
        build(n)
