"""Build the static Presentations course. Regenerate editable materials with deck.py first."""
import re
import zipfile
import subprocess
import sys
from html import escape as esc
from itertools import groupby
from deck import OUT, HERE, slides, preview

sources = {}
for line in (HERE/'sources.txt').read_text().splitlines():
    key, name, address = line.split('|')
    sources[key] = f'<li><a href="{esc(address)}">{esc(name)}</a></li>'

units, lessons = [], []
for line in (HERE/'lessons.txt').read_text().splitlines():
    if line.startswith('@ '):
        units.append(line[2:].split(' | '))
    elif line.startswith('# '):
        slug, title, sources_used = line[2:].split(' | ')
        lessons.append((slug, title, len(units), sources_used.split(), []))
    elif line:
        lessons[-1][-1].append(line)
keys = [lesson[0] for lesson in lessons]
assert len(set(keys)) == len(lessons) == 32 and len(units) == 8


def page(file, title, body):
    (OUT/(file+'.html')).write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Learning Center</title>
<link rel="stylesheet" href="../assets/reading-course.css">
<link rel="stylesheet" href="studio.css">
<script defer src="studio.js"></script>
</head>
<body>
<script src="../assets/courses.js" data-course="presentations"></script>
<header><a href="index.html">Presentations</a>
<nav aria-label="Course materials"><a href="rehearse.html">Rehearse</a><a href="index.html#notes">My notes</a><a href="presentation-kit.zip" download>Practice kit</a></nav></header>
<main>
{body}
</main>
</body>
</html>
''')


def prose(lines):
    parts = []
    for is_table, group in groupby(lines, lambda s:s.startswith('| ')):
        if is_table:
            head, *rows = [s[2:].split(' | ') for s in group]
            assert all(len(row) == len(head) for row in rows)
            parts.append('<table><thead><tr>'+''.join(f'<th scope="col">{esc(c)}</th>' for c in head)+'</tr></thead><tbody>')
            for row in rows:
                parts.append('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in row)+'</tr>')
            parts.append('</tbody></table>')
            continue
        for line in group:
            if line.startswith('~'):
                n = int(line[1:])
                parts.append(f'<figure>{preview(n)}<figcaption>Slide {n} · {esc(slides[n-1]["description"])}</figcaption></figure>')
                continue
            prefix, _, rest = line.partition(' ')
            tag = {'##':'h2', '>':'blockquote'}.get(prefix,'p')
            s = esc(line if tag == 'p' else rest)
            s = re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
            s = re.sub(r'([\u0600-\u06ff][\u0600-\u06ff ]*)',r'<bdi lang="ar" dir="rtl">\1</bdi>',s)
            parts.append(f'<{tag}>{s}</{tag}>')
    return '\n'.join(parts)


def slider(label, low, high, value):
    return f'<label>{label} <b>{value}</b><input type="range" aria-label="{label}" min="{low}" max="{high}" value="{value}"></label>'


def options(label, choices):
    return f'<label>{label} <select>'+''.join(f'<option>{esc(s)}</option>' for s in choices)+'</select></label>'


labs = {
    'contract': ('What time is actually left?', 'The host needs 30 seconds. You also want a 15-second buffer. Try reserving more time for questions.',
                 slider('Slot in minutes', 1, 12, 5) + slider('Discussion in minutes', 0, 6, 2)),
    'storyboard': ('Put the argument in order', 'Move the cards up or down. Use the committee’s order of questions above as your target.',
                   '<ol id="cards"></ol>'),
    'hierarchy': ('Rescue a crowded slide', 'Compare the original and the rewrite. Cover the slide and try to repeat the conclusion.',
                  options('Layout', ['Original','Rewrite','Cover the slide']) +
                  '<div id="draft"><b>Project update</b><p>Introduction · Objectives · Milestones · Findings · Decisions</p><p>Initial effort was 120 vs 90 min. Corrections took 32 more. Two false confirmations. Twelve synthetic enquiries.</p></div>' + preview(4)),
    'scale': ('Move the baseline', 'Predict how the apparent difference changes. The actual totals stay fixed.',
              slider('Axis starts at', 0, 119, 118) +
              '<div class="compare">Template · 120 min<i></i>Assisted · 122 min<i></i></div>'),
    'voice': ('Will your script fit?', 'Give yourself 60 seconds including pauses. Change the length before speeding up.',
              slider('Script words', 20, 200, 105) + slider('Spoken words per minute', 80, 200, 120) + slider('Seconds for pauses', 0, 30, 10)),
    'demo': ('Run the status test', 'The question is whether the supplier received this payment. Change the record, then choose wording that conveys what is known.',
             options('Verified record',['Dispatched only','Credit confirmed','Payment returned']) +
             options('Reply',['The supplier received it.','Sent. Receipt is unconfirmed.','The payment came back.'])),
    'challenge': ('Change just one entry', 'Keep the initial 90 minutes and the first repair of 12 minutes fixed. Try reversing the time result.',
                  slider('R10 repair minutes', 0, 30, 20)),
    'final': ('Score a rehearsal', 'Ask your listener for a score from zero to two in each area. Rehearse the weakest section again.',
              ''.join(slider(label, 0, 2, 1) for label in ('Purpose','Reasoning','Design','Delivery','Follow-through')) +
              '<label><input type="checkbox"> Listener understood the example was synthetic</label>')
}


def lab(key):
    if key not in labs:
        return ''
    title, task, controls = labs[key]
    return f'''<section class="lab" data-lab="{key}" hidden>
<small>Practice lab</small><h2>{title}</h2><p>{task}</p>
{controls}
<output aria-live="polite"></output><button type="button" class="reset">Reset</button></section>'''


def lesson(i, item):
    key, title, unit, refs, lines = item
    intro, *body = lines[:-5]
    assert [s[:2] for s in lines[-5:]] == ['? ', '= ', '! ', '+ ', '- '], key
    q, choices, why, task, answer = [s[2:] for s in lines[-5:]]
    correct, other = choices.split(' | ')
    options = [correct, other]
    if sum(map(ord, key)) % 2:
        options.reverse()
    buttons = ''.join(f'<button type="button" data-answer="{int(choice == correct)}">{esc(choice)}</button>' for choice in options)
    prev = keys[i-2]+'.html' if i>1 else 'index.html'
    nxt = keys[i]+'.html' if i<len(keys) else 'rehearse.html'
    page(key, title, f'''<article>
<p class="meta"><a href="index.html#unit-{unit}">Unit {unit} · {esc(units[unit-1][0])}</a> / Lesson {i:02} of {len(keys)}</p>
<h1>{esc(title)}</h1>
<p class="intro">{esc(intro)}</p>
<div class="reading">{prose(body)}</div>
{lab(key)}
<section class="quiz"><h2>What would you do?</h2>
<p>{esc(q)}</p>
<div class="choices" hidden>{buttons}</div><p role="status"></p>
<details><summary>Check the reasoning</summary><p><strong>{esc(correct)}</strong></p><p>{esc(why)}</p></details></section>
<section class="note" data-key="{key}"><h2>Try it with your talk</h2>
<p>{esc(task)}</p>
<div id="editor" hidden><label for="entry">Practice notes · Public or fictional material only</label>
<textarea id="entry" rows="4" dir="auto"></textarea>
<button type="button" id="save">Save in this browser</button>
<a href="index.html#notes">View or export</a><p role="status"></p></div>
<details><summary>Compare with the example</summary><p>{esc(answer)}</p></details></section>
<details><summary>Further reading</summary><ul class="sources">{''.join(sources[r] for r in refs)}</ul></details>
<footer><nav aria-label="Lesson navigation"><a href="{prev}" rel="prev">← {'Lesson '+str(i-1) if i>1 else 'Outline'}</a>
<a href="{nxt}" rel="next">{'Lesson '+str(i+1) if i<len(keys) else 'Timed rehearsal'} →</a></nav></footer>
</article>''')
    return f'## {i}. {title}\n\n{task}\n'


def home():
    blocks = []
    for num, (title, desc) in enumerate(units, 1):
        links = '\n'.join(f'<a href="{k}.html"><small>{i:02}</small>{esc(t)}{" · Lab" if k in labs else ""}</a>'
                          for i,(k,t,u,_,_) in enumerate(lessons,1) if u == num)
        blocks.append(f'<section id="unit-{num}"><small>Unit {num}</small><h2>{esc(title)}</h2><p>{esc(desc)}</p>{links}</section>')
    page('index','Presentations',f'''<div class="opening"><div>
<p class="meta">8 units · 32 lessons · 8 labs</p>
<h1>Presentations</h1>
<p class="intro">You have five minutes with a bank committee. A faster first reply turned into more work. Can you show what happened and get a decision before the chair moves on?</p>
<p class="actions"><a class="start" href="invitation.html">Start with the invitation →</a> <a href="#outline">Browse units</a></p></div>
<figure>{preview(4)}<figcaption>From the worked briefing · All figures are synthetic.</figcaption></figure></div>
<div class="routes">
<div><b>Speaking today?</b><p>Write <a href="opening.html">the opening</a>, practise <a href="close.html">the request</a> and try a <a href="rehearse.html">timed run</a>.</p></div>
<div><b>Turning a paper into slides?</b><p>Compare the <a href="../research/model.html">original teaching paper</a> with the <a href="kit/briefing.pdf">six-slide talk and two backup exhibits</a>.</p></div>
<div><b>Expecting objections?</b><p>Practise <a href="unknown.html">a missing number</a>, <a href="challenge.html">a contested result</a> and a <a href="rehearse.html#interrupt">surprise question</a>.</p></div>
</div>
<h2 id="outline">Course outline</h2>
<p>Use the fictional payment case or bring a public topic of your own. Each lesson includes a decision to make and a speaking or design task. The final exercise asks a listener to tell you what they understood.</p>
<div class="grid">{''.join(blocks)}</div>
<h2 id="kit">Practice materials</h2>
<p>Download the <a href="kit/briefing.pptx" download>editable PowerPoint with notes</a>, <a href="kit/briefing.pdf">PDF</a> or <a href="presentation-kit.zip" download>complete practice kit</a>. The kit includes a storyboard, speaker cues, a question log, a rehearsal scorecard and a follow-up template. For offline editing, install the included Atkinson Hyperlegible fonts if needed. The PDF embeds them. The PowerPoint bars are editable shapes. Update their widths and labels together if you change the numbers.</p>
<h2 id="notes">My presentation notes</h2>
<p>Save practice notes in any lesson. They stay in this browser on this site and may be visible to others using it. Keep sensitive material out. Export before clearing browser data. For offline use, download <a href="kit/workbook.md" download>all 32 prompts</a>.</p>
<div id="notebook" hidden><p role="status"></p><div id="entries"></div><button id="export">Export Markdown</button><button id="clear">Clear presentation notes</button></div>
<footer><a href="#outline">Back to outline ↑</a></footer>''')


def rehearse():
    frames = []
    script = []
    for n, s in enumerate(slides, 1):
        timing = str(s['time']) + ' seconds' if 'time' in s else 'Backup only'
        frames.append(f'''<div class="sheet" data-slide="{n}">{preview(n)}
<details><summary>Speaker cues · {timing}</summary><p>{esc(s['notes'])}</p></details>
<p class="description">{esc(s['description'])}</p></div>''')
        script.append(f"## {n}. {s['title']} · {timing}\n\n{s['notes']}\n")
    (OUT/'kit/cues.md').write_text('# Service committee briefing · Synthetic exercise\n\n'+'\n'.join(script))
    page('rehearse','Timed rehearsal',f'''<div id="stage"><p class="meta">Worked briefing · Synthetic exercise</p>
<h1>Rehearse the decision</h1>
<p>Choose a speaking slot. The full route uses slides 1–6. For two minutes use 1, 4 and 6. For thirty seconds stay on the decision slide. Use 7 and 8 for questions. Use the arrow keys or the buttons below the slide to move through your route. Changing the slot resets the timer. No microphone or recording is used.</p>
<details><summary>Try the short versions</summary>
<h3>Thirty seconds · Slide 6</h3>
<p>“Please approve two analyst-days for an offline test. In twelve invented payment enquiries, two assisted replies promised receipt without evidence. Repairing those replies erased the early time gain. Operations will test safer wording on fresh cases and return next Thursday. Customer messages stay unchanged.”</p>
<h3>Two minutes · Slides 1, 4 and 6</h3>
<p>Spend the first 25 seconds on the request and the difference between sent and received. Give the next 60 seconds to the chart. Point out 120 template minutes and 90 assisted minutes, then add the repairs of 12 and 20. Use the last 35 seconds to compare keeping templates with a bounded retest. Finish with the owner, reporting date and hold on customer use.</p></details>
<div id="clock" hidden><div class="row"><label>Speaking slot <select id="slot"><option value="300">5 minutes</option><option value="120">2 minutes</option><option value="30">30 seconds</option></select></label>
<strong role="timer" id="remaining">5:00</strong><div><button id="start">Start timer</button><button id="reset">Reset run</button></div></div>
<p id="position" role="status"></p></div>
{''.join(frames)}
<div class="row" id="move" hidden><div><button id="prev">← Previous</button><button id="next">Next →</button></div>
<label>Jump to <select id="jump">{''.join(f'<option value="{i}">{i} · {esc(s["label"])}</option>' for i,s in enumerate(slides,1))}</select></label><button id="back">Return to decision</button></div>
<div id="interrupt" hidden><h2>Take an interruption</h2><p>Keep the clock running. Answer aloud before opening the example.</p>
<button id="draw">Ask me a question</button><p id="question" aria-live="polite"></p>
<details id="response" hidden><summary>Compare your answer</summary><p></p></details></div>
<footer><nav><a href="final.html">Score the rehearsal</a><a href="kit/briefing.pptx" download>Download the deck</a></nav></footer></div>''')


if __name__ == '__main__':
    prompts = [lesson(i,item) for i,item in enumerate(lessons,1)]
    (OUT/'kit/workbook.md').write_text('# Presentation practice\n\n'+'\n'.join(prompts))
    home()
    subprocess.run([sys.executable, HERE.parent/'build_tutoring.py', 'presentations'], check=True)
    rehearse()
    with zipfile.ZipFile(OUT/'presentation-kit.zip','w') as archive:
        for path in sorted((OUT/'kit').iterdir()):
            if path.is_file() and not path.name.startswith('.'):
                archive.writestr(zipfile.ZipInfo(path.name), path.read_bytes(), zipfile.ZIP_DEFLATED)
    print(f'Built {len(lessons)} lessons, {len(labs)} labs and a rehearsal deck.')
