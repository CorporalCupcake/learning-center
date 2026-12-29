from common import code, md, save, split_script
from inventory import HERE, WORKSHOPS, ARCHIVE, notebooks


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
    files = notebooks()
    for n, name in enumerate(files, 1):
        project = WORKSHOPS[(n-1)//4]
        step = (n-1)%4+1
        slug, _, example = project['workshops'][step-1]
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
        extra = ARCHIVE + example['path']
        cells.append(md(f'{nav}\n\n<details><summary>One optional worked example</summary>'
                        f'<p><a href="{extra}">{example["title"]}</a> · Online reference. '
                        'Continue directly to the next decision if you met the checkpoint.</p></details>'))
        save(name, cells)


if __name__ == '__main__':
    core()
