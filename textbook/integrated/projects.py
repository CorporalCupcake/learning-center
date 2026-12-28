from common import code, md, save, split_script
from inventory import HERE, PROJECTS, route
import sys


def build(n):
    p = PROJECTS[n]
    opening,*parts = (HERE/f'{n}.md').read_text().split('\n@@\n')
    assert len(parts)==3
    prev = PROJECTS[n-1]['file'] if n>1 else '00-start.ipynb'
    after = PROJECTS[n+1]['file'] if n<8 else '00-start.ipynb'
    nav = f'[Previous]({prev}) · [Course and progress](00-start.ipynb) · [Next]({after})'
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
        links = '\n'.join(f'- [{s["title"]}]({s["file"]})' for s in studies)
        cells.append(md(f'<a id="stage-{i}"></a>\n\n## {step} · {stage}\n\n'
                        f'**Study at this stage**\n\n{links}'))
        cells.extend(split_script(part))
        cells.append(md(f'**Record {step}** · {studies[-1]["prompt"]} [Compare after writing]({studies[-1]["file"]})'))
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
    start()
    for n in map(int,sys.argv[1:] or range(1,9)):
        build(n)
