"""Build the static Research course from the lesson manuscript, checks and kit."""
from html import escape as e
from pathlib import Path
from itertools import groupby
import re
import zipfile

SRC = Path(__file__).resolve().parent
OUT = SRC.parents[1] / 'research'


def read(name):
    return (SRC / name).read_text(encoding='utf-8').strip()


def write(name, html):
    (OUT / name).write_text(html.strip() + '\n', encoding='utf-8')


def records(name):
    result = {}
    for row in read(name + '.txt').splitlines():
        key, *fields = row.split('|')
        assert key not in result
        result[key] = fields
    return result


sources = records('sources')
checks = records('checks')
units, lessons = [], []
for line in read('lessons.txt').splitlines():
    if line.startswith('@ '):
        title, description = line[2:].split(' | ')
        units.append((title, description))
    elif line.startswith('# '):
        key, title, refs = line[2:].split(' | ')
        lessons.append((key, title, len(units), refs, []))
    elif line:
        lessons[-1][-1].append(line)

keys = [lesson[0] for lesson in lessons]
assert set(keys) == checks.keys() and len(keys) == len(set(keys)) == 40


def page(title, body, link='outline', quiz=False):
    scripts = ''
    if quiz:
        scripts = '''<link rel="stylesheet" href="../assets/trace.css">
<script defer src="../assets/trace.js"></script>'''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · Learning Center</title>
<link rel="stylesheet" href="../assets/reading-course.css">
{scripts}
<link rel="stylesheet" href="research.css">
<script defer src="desk.js"></script>
</head>
<body>
<script src="../assets/courses.js" data-course="research"></script>
<header><a href="index.html#{link}">Research &amp; White Papers</a>
<nav aria-label="Course materials"><a href="index.html#notebook">Notebook</a><a href="model.html">Model paper</a><a href="research-kit.zip" download>Download kit</a></nav></header>
<main>
{body}
</main>
</body>
</html>'''


def references(refs):
    items = []
    for key in refs.split():
        label, url = sources[key]
        items.append(f'<li><a href="{e(url)}">{e(label)}</a></li>')
    return '<ul class="sources">' + '\n'.join(items) + '</ul>'


def prose(lines):
    pieces = []
    for table, group in groupby(lines, lambda line: line.startswith('| ')):
        if table:
            head, *rows = [line[2:].split(' | ') for line in group]
            assert rows and all(len(row) == len(head) for row in rows)
            pieces.append('<table><thead><tr>' + ''.join(
                f'<th scope="col">{e(c)}</th>' for c in head) + '</tr></thead><tbody>')
            for row in rows:
                pieces.append('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in row) + '</tr>')
            pieces.append('</tbody></table>')
        else:
            for line in group:
                prefix, _, rest = line.partition(' ')
                tag = {'##': 'h2', '###': 'h3', '>': 'blockquote'}.get(prefix, 'p')
                content = e(rest if tag != 'p' else line)
                content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
                content = re.sub(r'([\u0600-\u06ff][\u0600-\u06ff ]*)', r'<bdi dir="rtl" lang="ar">\1</bdi>', content)
                pieces.append(f'<{tag}>{content}</{tag}>')
    return '\n'.join(pieces)


def quiz(key):
    scene, code, answer, question, right, wrong, why = checks[key]
    kind = 'text' if answer in ('True', 'False') else 'number'
    idx = sum(map(ord, key)) % 2
    choices = [wrong, right] if idx else [right, wrong]
    options = '\n'.join(f'<label><input type="radio" name="reason" value="{j}"><span>{e(c)}</span></label>'
                        for j, c in enumerate(choices))
    prompt = 'Your answer in numbers'
    example = ''
    if code:
        prompt = 'True or False?' if kind == 'text' else 'What number does it print?'
        program = e(code.replace('\\n', '\n'))
        example = f'<pre tabindex="0" aria-label="Python example"><code class="language-python">{program}</code></pre>'
    return f'''<section class="trace" aria-labelledby="check">
<h2 id="check">{'Predict the output' if code else 'Work it out by hand'}</h2>
<p>{e(scene)}</p>{example}
<form data-reason="{idx}" data-kind="{kind}" hidden>
<label>{prompt} <input type="text" name="guess" required autocomplete="off"></label>
<fieldset><legend>{e(question)}</legend>{options}</fieldset>
<button type="submit">Check both answers</button><span class="feedback" role="status"></span>
</form>
<details class="walkthrough"><summary>Check your reasoning</summary><p>{'The program prints' if code else 'The answer is'} <samp>{e(answer)}</samp>. {e(why)}</p>
<p><strong>{e(right)}</strong></p></details></section>'''


# Each control holds the initial value as well as the permitted range.
labs = {
    'screening': ('Follow the missing reports', 'Start with six reports sought. Change how many you could obtain. One assessed report is ineligible, and two eligible reports cover the same study.',
                  [('Reports obtained', 3, 6, 5)]),
    'cause': ('Change the other team', 'The assisted team still gains four. Predict the comparison if both teams improve equally.',
              [('Other team’s gain per hour', -2, 7, 3)]),
    'bias': ('Change who gets an answer', 'Keep nine correct answers and twenty assignments. What happens to the two rates when the system attempts more difficult cases?',
             [('Answers given', 9, 20, 10)]),
    'measures': ('Which total is lower?', 'Keep the first repair at twelve minutes. Change the second. Find the tie before reading the result.',
                 [('Second repair in minutes', 0, 40, 20)]),
    'value': ('Test the price of a faster workflow', 'For two errors and thirty minutes initially saved, change the combined repair time and fee. Each minute of capacity is valued at SAR 2.',
              [('Total repair minutes', 0, 60, 32), ('Fee per batch in SAR', 0, 80, 6)]),
    'figures': ('Reveal the missing segment', 'Start with initial effort. Add the recorded repair minutes gradually and watch the right end of the lower bar.',
                [('Assisted repair minutes included', 0, 32, 0)]),
    'impact': ('How much is unknown?', 'Fifty teams were invited. Six have confirmed use and all other respondents report no use. What range remains possible?',
               [('Replies received', 6, 50, 10)])
}


def lab(key):
    if key not in labs:
        return ''
    title, task, controls = labs[key]
    fields = ''.join(f'''<label>{e(label)} <b>{value}</b>
<input type="range" min="{low}" max="{high}" value="{value}" aria-label="{e(label)}"></label>'''
                     for label, low, high, value in controls)
    return f'''<section class="lab" data-lab="{key}" hidden>
<small>Interactive lab · Synthetic example</small>
<h2>{title}</h2><p>{e(task)}</p>{fields}
<div class="bars" aria-hidden="true"></div><output aria-live="polite"></output>
<button type="button">Reset values</button></section>'''


def lesson_page(n, lesson):
    key, title, unit, refs, lines = lesson
    intro, *body, question, answer, task = lines
    assert question.startswith('? ') and answer.startswith('! ') and task.startswith('+ ')
    prev = keys[n - 2] + '.html' if n > 1 else 'index.html'
    following = keys[n] + '.html' if n < len(keys) else 'model.html'
    downloads = ''
    if key in ('cleaning', 'measures', 'reproduce', 'protocol', 'defence', 'structure', 'extraction'):
        downloads = '<p class="materials"><a href="index.html#materials">Practice files and templates</a> · <a href="research-kit.zip" download>Download the full kit</a></p>'
    extras = {
        'watch': ('weekly-brief.md', 'Weekly technology brief'),
        'anatomy': ('appraisal.md', 'Critical reading sheet'),
        'challenge': ('review.csv', 'Review log'),
        'signoff': ('release.csv', 'Release checklist'),
        'correction': ('changes.csv', 'Change register'),
    }
    if key in extras:
        file, label = extras[key]
        downloads = f'<p class="materials"><a href="kit/{file}" download>{label}</a></p>'
    return page(title, f'''<article>
<p class="meta">Unit {unit} · {e(units[unit-1][0])} / Lesson {n:02} of {len(keys)}</p>
<h1>{e(title)}</h1>
<p class="intro">{e(intro)}</p>
{downloads}
<div class="reading">
{prose(body)}
</div>
{lab(key)}
{quiz(key)}
<h2>Change one detail</h2><p>{e(question[2:])}</p>
<details><summary>Compare your answer</summary><p>{e(answer[2:])}</p></details>
<section class="note" data-key="{key}">
<h2>Build your paper</h2>
<p class="task">{e(task[2:])}</p>
<div hidden class="editor"><label for="entry">Practice notes · Use only fictional or public material</label>
<textarea id="entry" rows="5"></textarea>
<button type="button" id="save">Save on this device</button> <a href="index.html#notebook">Review or export notes</a>
<p role="status"></p></div></section>
<details class="source-notes"><summary>Sources and methods</summary>{references(refs)}</details>
<footer><nav aria-label="Lesson navigation">
<a rel="prev" href="{prev}">← {'Lesson ' + str(n-1) if n > 1 else 'Outline'}</a>
<a rel="next" href="{following}">{'Lesson ' + str(n+1) if n < len(keys) else 'Model paper'} →</a>
</nav></footer></article>''', f'unit-{unit}', True)


def home():
    blocks = []
    for number, (title, description) in enumerate(units, 1):
        links = [f'<a href="{key}.html"><small>{n:02}</small>{e(t)}{" · Lab" if key in labs else ""}</a>'
                 for n, (key, t, u, _, _) in enumerate(lessons, 1) if u == number]
        blocks.append(f'<section id="unit-{number}"><small>Unit {number}</small><h2>{e(title)}</h2>'
                      f'<p>{e(description)}</p>' + '\n'.join(links) + '</section>')
    files = ''.join(f'<a href="kit/{p.name}" download>{p.name}</a>' for p in sorted((OUT/'kit').glob('*'))
                    if p.is_file() and not p.name.startswith('.'))
    return page('Research & White Papers', f'''
<p class="meta">{len(units)} units · {len(keys)} lessons · {len(labs)} labs</p>
<h1>Research &amp; White Papers</h1>
<p class="intro">A director sends you a headline about AI and asks whether the bank can budget for a 15% saving. Trace the story to its source, try the work yourself and write a paper you can defend when someone challenges the numbers.</p>
<p class="actions"><a class="start" href="decision.html">Start with the headline →</a> <a href="#materials">Get the practice files</a> <a href="#notebook">View your notebook</a></p>
<div class="guide">
<div><b>For a weekly update</b><p>Set up <a href="watch.html">a technology watch</a>, check versions and use the <a href="updates.html">update routine</a>.</p></div>
<div><b>For a paper on your desk</b><p>Start with <a href="anatomy.html">a ten-minute read</a>. Trace the claims, inspect the comparison and write a critique.</p></div>
<div><b>For a publication</b><p>Work through the units in order. Compare your draft with the <a href="model.html">worked white paper</a> and practise responding to review.</p></div>
</div>
<p>Published studies are identified in the text. Bank exercises and all practice data are fictional. The short Python examples can be traced on paper. The answer checker compares your predictions locally. It does not execute code.</p>
<h2 id="outline">Course outline</h2>
<div class="grid">{''.join(blocks)}</div>
<h2 id="materials">Research kit</h2>
<p><a href="research-kit.zip" download>Download all files together</a> and start with README.md. Use a spreadsheet or Python 3.9 or later. The <a href="model.html">worked example</a> shows the final result. Replace the sample entries with your own permitted material when working offline.</p>
<details><summary>Download individual files</summary><div class="files">{files}</div></details>
<h2 id="notebook">Your research notebook</h2>
<p>Each lesson gives you one writing task. Saving is optional. Notes stay in this browser on this site and may be visible to others using it. Use only public or fictional information. Export a copy before clearing browser data. For local files, use the downloadable workbook prompts.</p>
<p><a href="prompts.md" download>Download all 40 prompts</a></p>
<div id="desk" hidden><p id="status" role="status"></p><div id="entries"></div>
<button id="export">Export notebook as Markdown</button>
<button id="clear">Clear saved practice notes</button></div>
<footer><a href="#outline">Back to the outline ↑</a></footer>''')


def build():
    prompts = []
    for n, lesson in enumerate(lessons, 1):
        write(lesson[0]+'.html', lesson_page(n, lesson))
        prompts.append(f'## {n}. {lesson[1]}\n\n{lesson[-1][-1][2:]}')
    write('prompts.md', '# Research notebook\n\n' + '\n\n'.join(prompts))
    write('index.html', home())
    write('model.html', page('When faster payment replies require more work',
                            read('model.html').replace('<!-- references -->', references('journal working'))))
    with zipfile.ZipFile(OUT/'research-kit.zip', 'w') as kit:
        for path in sorted((OUT/'kit').glob('*')) + [OUT/'prompts.md']:
            if path.is_file() and not path.name.startswith('.'):
                kit.writestr(zipfile.ZipInfo(path.name), path.read_bytes(), zipfile.ZIP_DEFLATED)
    print(f'Built {len(lessons)} lessons, {len(labs)} labs and a practice kit.')


if __name__ == '__main__':
    build()
