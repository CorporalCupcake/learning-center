"""Adapt the complete lesson bodies to navigable Jupyter studies, with local experiments."""
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
import shutil
from urllib.parse import urljoin, urlsplit

from bs4 import Comment, NavigableString
from common import code, md, save
from inventory import ROOT, OUT, HERE, PROJECTS, RESOURCES, clean, inventory, read, route, write_csv


SHEETS = route()[-1]['file']+'#sheets'

# In these source expressions, paired multiplication signs became emphasis.
PRODUCTS = {'A086': ['L', 'T', 'd'], 'A143': ['A'], 'A164': ['2+6'],
            'A187': ['p+f'], 'B061': ['LGD'], 'B062': ['LGD']}

# Preserve the distinctions in the original examples but repair overgeneralisations.
REPLACEMENTS = json.loads((HERE/'replacements.json').read_text())
EDITS = {
    'Q058': {'Pasqal’s catalogue dated 7 December 2026':'The Pasqal catalogue used in this case',
             'Pasqal · Combining gates and native interactions':'Digital-Analog Quantum Computation · Parra-Rodriguez et al.'},
    'Q064': {'Pasqal · Combining gates and native interactions':'Digital-Analog Quantum Computation · Parra-Rodriguez et al.'},
    'Q082': {'Nature Communications · Demonstration of quantum-digital payments':'Demonstration of quantum-digital payments · Author preprint'},
    'Q083': {'BIS workshop · Economic capital and unexpected losses':'Basel Committee · Range of practices and issues in economic capital frameworks'},
    'A019': {'Text embeddings land mostly between 0.2 and 0.9, and "close" differs by model.':
             'The distribution depends on the encoder and corpus. Estimate it on representative pairs.',
             'zero is a right angle.':'for two nonzero vectors, a zero dot product means a right angle. A zero vector has no direction.'},
    'A027': {'Needs only a measurable error,':'Needs a usable slope or slope estimate,',
             'so it works for any model, including neural networks.':
             'which backpropagation supplies for differentiable network operations. Counting wrong labels directly gives flat regions and jumps.',
             'Real surfaces are not clean bowls. Three upgrades fix that.':
             'On an irregular surface, each of these methods changes the update. None guarantees a global minimum.',
             'it needs only a measurable error, never a formula for the answer':
             'a usable gradient can suffice without a formula for the minimiser',
             'Nearly every real model uses this form.':'This is common in neural network training.',
             'the model is memorising.':'check for overfitting and noise in the validation estimate.'},
    'A048': {'People choose it,': 'Choose the cutoff',
             ' separately.': ' based on the cost of missing spam and the cost of losing real mail.',
             '; you pick a': '. You choose a',
             'above which it says "yes", then measure the result with': 'at or above which it says “yes”. Measure the result with',
             ', and check that the score can be trusted as a probability (': '. Check whether predicted probabilities match the observed frequencies (',
             'Count the two kinds of mistake: precision and recall': 'How do false alarms and missed spam affect precision and recall?',
             'Count two kinds of mistake separately: recall and precision. At 0.5 the filter sorts the 200 emails into four boxes.':
             'At a threshold of 0.5, the filter misses 7 spam messages and sends 17 genuine emails to the spam folder. Each mistake affects a different rate.',
             '"recall 99%" is easy, just flag everything.': 'flagging everything gives 100% recall, but only 40 of the 200 flagged emails are spam.',
             'blends the two but treats both mistakes as equally costly, so ask "at what threshold?".':
             'is the harmonic mean of precision and recall. It gives them equal weight. Report the threshold and check the actual cost of each type of mistake separately.'},
    'A190': {'a 2026 "Digital Omnibus" defers high-risk obligations to 2 December 2027.':
             'the European Commission distinguishes certain Annex III uses (2 December 2027) from high-risk systems embedded in regulated products (2 August 2028).'},
}

# These source examples were fragments. Supply small, local inputs and expected invariants.
SETUPS = {
 ('A041',2): ('Use six training rows and two later rows. Fit the median, then the scale, only on the first six. The second probability column corresponds to class 1 in this binary example.',
 '''import numpy as np
X_train = np.array([[1.], [2.], [np.nan], [4.], [5.], [6.]])
y_train = [0, 0, 0, 1, 1, 1]
X_valid = np.array([[1.], [5.]])''', 'assert probabilities[1] > probabilities[0]'),
 ('A045',0): ('Here a step in a continuous amount occurs at 40. Give each possible leaf enough training cases. Two probes on opposite sides of the step check the split, without estimating future accuracy.',
 '''import numpy as np
X_train = np.arange(80).reshape(-1, 1)
y_train = np.where(X_train[:, 0] < 40, 20., 60.)
X_valid = np.array([[17.], [63.]])''','assert predicted_amounts[0] < predicted_amounts[1]'),
 ('A045',1): ('Build three disjoint validation folds for this exchangeable toy example. Each factory makes a fresh base learner. One column comes from a straight boundary and one from a short tree. Each row must be scored once while held out. The final fit would still need its own independent test.',
 '''from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
X = X_train
y = (y_train > 20).astype(int)
folds = list(StratifiedKFold(3, shuffle=True, random_state=9).split(X, y))
base_factories = [LogisticRegression, lambda: DecisionTreeClassifier(max_depth=2, random_state=9)]
meta_model = LogisticRegression()
assert sorted(np.concatenate([held for _, held in folds])) == list(range(len(y)))''',
 'assert np.isfinite(meta_features).all()'),
 ('A068',1): ('Use one batch of two rows on the CPU. A linear layer maps two inputs to one logit per row. Use column labels so each prediction meets exactly one outcome. The optimiser subtracts 0.1 times each gradient.',
 '''torch.manual_seed(12)
device = "cpu"
model = torch.nn.Linear(2, 1)
loader = [(x, y[:, None])]
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
before = model.weight.detach().clone()''','assert not torch.equal(before, model.weight)'),
 ('A070',2): ('Split three examples into groups of two and one. Sum each microbatch loss and divide by the total number of rows before accumulating. This gives each row the same influence. Compare with the gradient of the unsplit batch before stepping.',
 '''import torch
torch.manual_seed(42)
model = torch.nn.Linear(1, 1)
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
loss_function = torch.nn.functional.binary_cross_entropy_with_logits
x, y = torch.tensor([[0.], [1.], [3.]]), torch.tensor([[0.], [0.], [1.]])
group = [(x[:2], y[:2]), (x[2:], y[2:])]
reference = torch.autograd.grad(loss_function(model(x), y), model.weight)[0]''',
 'assert torch.allclose(model.weight.grad, reference)'),
}

# Standalone SVG images retain their original vector geometry and local palettes.
PALETTE = (ROOT/'assets/applications.css').read_text().split('@media')[0].replace('.application',':root')
PALETTE += ':root{--type:system-ui,sans-serif;--card:white;--wash:#efedf7;--rule:#dad9e1;background:white;color:#13202a} text{font-family:system-ui,sans-serif}'
SCASE = {'viewbox':'viewBox','markerwidth':'markerWidth','markerheight':'markerHeight',
         'refx':'refX','refy':'refY','preserveaspectratio':'preserveAspectRatio','markerunits':'markerUnits',
         'textlength':'textLength','lengthadjust':'lengthAdjust','pathlength':'pathLength'}


def svg_file(svg, style, filename):
    for node in [svg,*svg.find_all()]:
        for key in list(node.attrs):
            if key in SCASE:
                node[SCASE[key]] = node.attrs.pop(key)
    svg['xmlns'] = 'http://www.w3.org/2000/svg'
    if 'viewBox' in svg.attrs:
        _,_,w,h = svg['viewBox'].split()
        svg['width'],svg['height'] = w,h
    style = re.sub(r'(?:#applied-\d+|\.(?:application|figure))\s+', '', style)
    style = PALETTE + '.pic .ax,.pic .grid{fill:none;stroke:var(--line)}' + style
    source = str(svg)
    pos = source.index('>')+1
    (OUT/filename).write_text(source[:pos]+'<style>'+escape(style)+'</style>'+source[pos:])


def lab_file(doc, node, key, title, folder):
    """Keep the original simulator and controls together, without site navigation or tracking."""
    css = [t.text for t in doc.select('style')]
    for t in doc.select('link[rel=stylesheet]'):
        css.append((folder/t['href']).read_text())
    scripts = []
    for t in doc.select('script'):
        src = t.get('src','')
        if not src:
            scripts.append(t.text)
        elif Path(src).name in ('lesson.js','reading.js','labs.js','mode-labs.js','finance-labs.js',
                                'readout.js','first-program.js','two-dots.js'):
            if src.endswith('reading.js') and 'experiment' not in node.get('class',[]):
                continue
            scripts.append((folder/src).read_text())
    assert scripts, key
    style = re.sub(r'@import[^;]*;', '', '\n'.join(css))
    style += ':root{--type:system-ui,sans-serif}body{padding:12px;max-width:750px;margin:auto} .lab,.figure{margin:0!important}output{white-space:pre-line}'
    content = str(node)
    # Native HTML control labels have no MathJax dependency.
    for a,b in [(r'\(',''),(r'\)',''),(r'\pi','π'),(r'\theta','θ'),(r'\beta','β'),(r'\gamma','γ'),(r'^\circ','°'),(r'\,\mu\mathrm{m}',' µm'),(r'\sin^2','sin²')]:
        content=content.replace(a,b)
    html = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(title)}</title><style>{style}</style><body><main><article class="prose">'
            f'<div class="application">{content}</div></article></main>'
            + ''.join('<script>'+s+'</script>' for s in scripts) + '</body></html>')
    (RESOURCES/'labs'/f'{key}.html').write_text(html)


def math_text(text):
    # Convert TeX delimiters once, protecting the dollar signs in prices.
    bits = re.split(r'(\\\[.*?\\\]|\\\(.*?\\\))',text,flags=re.S)
    for i,part in enumerate(bits):
        if i%2:
            mark = '$$' if part.startswith(r'\[') else '$'
            bits[i] = mark+part[2:-2].strip()+mark
        else:
            bits[i] = part.replace('$','&#36;')
    return ''.join(bits)


def render_lesson(key, lesson, lookup):
    path = ROOT/lesson['path']
    doc = read(path)
    a = doc.article
    for old,new in EDITS.get(key,{}).items():
        node = a.find(string=lambda t:t and old in t)
        assert node is not None, (key,old)
        node.replace_with(node.replace(old,new))
    for factor in PRODUCTS.get(key, []):
        emphasis = a.find('em', string=factor)
        assert emphasis is not None, (key, factor)
        emphasis.replace_with(' × '+factor.replace('+', ' + ')+' × ')
    for node in a.select('nav,footer,button.done-btn,.tutor-draft,script,h1'):
        node.decompose()
    for node in a.select('p.meta'):
        if 'Lesson ' in clean(node) or 'Unit ' in clean(node):
            node.decompose()
    for t in a.find_all(string=lambda t:isinstance(t,Comment)):
        t.extract()
    for form in a.select('form'):
        # Keep the alternatives and the worked reasoning. A notebook has no submit button.
        replacement = doc.new_tag('div')
        fallback = form.find_next_sibling('noscript')
        question = fallback.p if fallback else form.legend
        if question and (clean(question) != 'Which explanation fits?' or not form.find_previous_sibling('p')):
            question.name = 'p'
            replacement.append(question)
        ol = doc.new_tag('ol')
        for choice in form.select('fieldset label'):
            choice.input.decompose()
            choice.name = 'li'
            ol.append(choice)
        replacement.append(ol)
        form.replace_with(replacement)
    for t in a.select('noscript'):
        t.decompose()
    for t in a.select('math'):
        formula = t.annotation.get_text().strip()
        # The source typeset pairs of dollar prices as three equations.
        if key=='A045' and formula.startswith(('300k,','380k. Their','30k and')):
            t.replace_with('$'+formula+' $')
        elif t.get('display')=='block':
            t.replace_with(r'\['+formula+r'\]')
        else:
            t.replace_with(r'\('+formula+r'\)')
    for t in a.select('a[href]'):
        href = t['href']
        if href.startswith('http'):
            if href in REPLACEMENTS:
                t['href'] = REPLACEMENTS[href][0]
            continue
        part = urlsplit(href)
        target = (path.parent/part.path).resolve()
        if target in lookup:
            t['href'] = lookup[target]
        elif target.suffix=='.py':
            t['href'] = 'resources/'+target.name
        elif target.suffix=='.csv':
            t['href'] = 'resources/data/'+target.name
        elif target.parent.name=='practice' and target.name=='index.html':
            t['href'] = SHEETS
        elif 'project-management' in target.parts:
            t['href'] = urljoin('https://corporalcupcake.github.io/'+str(lesson['path']),href)
        else:
            raise ValueError((key,href))
    # Remove only page controls. Keep the full printed answer, including all its steps.
    lab = a.select_one('div.lab,.experiment,figure#sim,figure#vec,figure#col')
    if lab:
        lab_file(read(path),lab,key,lesson['title'],path.parent)
        lab.name = 'experiment'
    style = '\n'.join(t.text for t in doc.select('style'))
    for i,t in enumerate(a.select('svg'),1):
        if t.find_parent('experiment'):
            continue
        filename = f'resources/figures/{key}-{i}.svg'
        if key=='A048' and i==1:
            # The original alternative text conflicts with the four printed cell counts.
            t['aria-label'] = ('Of 40 spam emails, 33 flagged and 7 missed. '
                               'Of 160 real emails, 17 flagged and 143 passed.')
        label = t.get('aria-label') or clean(t) or lesson['title']
        svg_file(t,style,filename)
        figure = doc.new_tag('img',src=filename,alt=label)
        t.replace_with(figure)
    for seq in a.select('.unit-map'):
        for number in seq.select('li > b'):
            number.decompose()
    # These labels were on separate lines only because of the site's CSS.
    for label in a.select('.callout > span.k, .route > li > strong'):
        label.name = 'strong'
        label.insert_after(doc.new_tag('br'))
    for title in a.select('.fig-head > .fig-title'):
        title.name = 'strong'
    for node in a.find_all(True):
        if node.name in ('experiment','pre','code') or node.find_parent('experiment'):
            continue
        keep = {'href','src','alt','rowspan','colspan','dir','open','start'}
        if node.get('id','').startswith('section-'):
            keep.add('id')
        node.attrs = {k:v for k,v in node.attrs.items() if k in keep}
    cells = []
    buf = []
    meta = dict(lesson=key)
    def flush():
        if buf:
            text = '\n\n'.join(buf).strip()
            if text:
                cells.append(md(text,**meta))
            buf.clear()

    def put(text):
        text = text.strip()
        # Some figure titles repeat the heading immediately above them.
        if buf and buf[-1].startswith('#') and buf[-1].lstrip('# ') == text.rstrip('.'):
            return
        if text:
            buf.append(text)

    def inline(t):
        if isinstance(t,NavigableString):
            return math_text(str(t))
        if t.name in ('code','samp'):
            return '`'+t.get_text()+'`'
        if t.name=='br':
            return '  \n'
        body = ''.join(inline(c) for c in t.children)
        if t.name=='a':
            return f'[{body}]({t["href"]})'
        if t.name in ('b','strong','em','i','sup','sub'):
            return f'<{t.name}>{body}</{t.name}>'
        return body

    def html(t):
        # Markdown processors skip raw HTML blocks. Leave TeX in MathJax-compatible delimiters.
        for child in list(t.find_all(string=True)):
            if child.find_parent('pre'):
                continue
            child.replace_with(math_text(str(child)))
        return re.sub(r'\n\s*\n', '\n', str(t).replace('&amp;#36;', '&#36;'))

    def emit_children(parent):
        # Containers can mix blocks with unwrapped prose. Preserve all spaces
        # and punctuation until a whole run of inline siblings is complete.
        run = []
        for child in list(parent.children):
            if isinstance(child,NavigableString) or child.name in (
                    'span','strong','small','em','b','a','code','samp','i','sub','sup','br'):
                run.append(inline(child))
            else:
                put(''.join(run))
                run.clear()
                emit(child)
        put(''.join(run))

    def emit(t):
        tag = t.name
        if tag=='experiment':
            put(f'Predict what will change, then run the cell or [open the simulator](resources/labs/{key}.html).')
            flush()
            cells.append(code(f'from desk import lab\nlab("{key}")',**meta))
        elif tag=='img':
            put('!['+math_text(t['alt']).replace('[','(').replace(']',')')+']('+t['src']+')')
        elif tag=='pre':
            sample = t.get_text().strip('\n')
            cls = t.code.get('class',[]) if t.code else []
            if 'language-python' in cls or t.get('aria-label')=='Python solution':
                j = programs.index(t)
                setup = SETUPS.get((key,j))
                if setup:
                    put(setup[0])
                    sample = setup[1]+'\n\n'+sample+'\n'+setup[2]
                if key=='A033' and j==5:
                    sample+='\n\ntest_evidence_permissions()'
                flush()
                cells.append(code(sample,**meta))
            else:
                lang = 'sql' if 'language-sql' in cls or sample.startswith('SELECT') else 'text'
                put(f'```{lang}\n{sample}\n```')
        elif tag in ('h2','h3','h4'):
            if sum(map(len,buf))>2000:
                flush()
            put('#'*(int(tag[1])+1)+' '+inline(t))
        elif tag in ('p','figcaption'):
            put(inline(t))
        elif tag=='hr':
            put('---')
        elif tag in ('ul','ol','details','table') and not t.select_one('pre,experiment,img'):
            put(html(t))
        elif tag=='summary':
            put('**'+inline(t)+'**')
        else:
            if t.has_attr('id'):
                flush()
                put(f'<a id="{key}-{t["id"]}"></a>')
            emit_children(t)
        if sum(map(len,buf))>4300:
            flush()
    programs = list(a.select('pre'))
    put(f'<a id="{key}"></a>\n\n## {key} · {math_text(lesson["title"])}')
    if key in ('A190','B060','B061','B036','Q058','Q066','Q080'):
        put('> **Scope of this case.** Regulatory dates and device characteristics describe the cited snapshot. Check the current primary text, applicable entity and access contract before acting. See the [reference register](reference/references.csv) for verification limits.')
    if key=='A190':
        put('[European Commission implementation timeline](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)')
    if key=='Q013':
        put('**Notebook setup.** Qiskit is already in the course environment. Run the cells here. The standalone setup in the case describes a separate terminal session.')
    if key in ('Q022','Q028','Q030'):
        put('**Wire order.** The local simulator places wire zero at the left. In a Qiskit display of a two-bit register the rightmost digit is bit zero. For the same named wires, local 10 corresponds to Qiskit 01 under same-index measurement. See [IBM bit ordering](https://quantum.cloud.ibm.com/docs/en/guides/bit-ordering).')
    emit_children(a)
    flush()
    return cells


def spreadsheet():
    a = read(ROOT/'banking-treasury/practice/index.html').article.select_one('.reading')
    for t in a.select('a'):
        t['href']='resources/data/'+t['href']
    for h in a.select('h2'):
        h.name='h3'
    return md('<a id="sheets"></a>\n\n## Replicate all three decisions in a spreadsheet\n\n'
              'Use a fresh sheet for each fictional file. Work the cases independently, then reconcile with Projects 1 and 5.\n\n'+str(a).replace('$','&#36;'))


def build():
    studies,lessons,notes = inventory()
    for folder in ('figures','labs','data'):
        (RESOURCES/folder).mkdir(exist_ok=True)
    for f in (ROOT/'banking-treasury/practice').glob('*.csv'):
        shutil.copyfile(f,RESOURCES/'data'/f.name)
    for f in ('quantum_lab.py','deutsch.py'):
        shutil.copyfile(ROOT/'quantum-computing'/f, RESOURCES/f)
    refs = defaultdict(list)
    for k,_,url in notes:
        refs[url].append(k)
        if url in REPLACEMENTS:
            refs[REPLACEMENTS[url][0]].append(k)
    for n in PROJECTS:
        for url in re.findall(r'\]\((https://[^)]+)\)', (HERE/PROJECTS[n]['file']).with_suffix('.md').read_text()):
            refs[url].append('Project '+str(n))
    records = [dict(url=u,access=status,page=title if title!='Internal Error ()' else '',
                    lessons=' | '.join(sorted(set(refs[u]))),replacement=REPLACEMENTS.get(u,[''])[0]) for u,status,title in json.loads((HERE/'reference-check.json').read_text())]
    assert not set(refs)-{r['url'] for r in records}
    write_csv('references.csv',records)
    lookup = {(ROOT/d['path']).resolve():d['anchor'] for d in lessons.values()}
    for i,s in enumerate(studies):
        p=PROJECTS[s['project']]
        dest = f'{p["file"]}#stage-{s["stage"]}'
        nav = [f'[Project {s["step"]}]({dest})','[Course](00-start.ipynb)']
        for j,label in [(i-1,'Previous study'),(i+1,'Next study')]:
            if 0<=j<len(studies) and studies[j]['project']==s['project']:
                nav.append(f'[{label}]({studies[j]["file"]})')
        toc='\n'.join(f'- [{k} · {math_text(lessons[k]["title"])}](#{k})' for k in s['keys'])
        cells = [md(' · '.join(nav)+f'\n\n# Study {s["number"]} · {s["title"]}\n\n**{p["stages"][s["stage"]-1]}**\n\n{s["prompt"]}\n\n{toc}')]
        for k in s['keys']:
            cells.extend(render_lesson(k,lessons[k],lookup))
            if k=='Q030':
                cells.extend([md('### Verify all four functions in this kernel\n\nThe supplied [Deutsch module](resources/deutsch.py) builds a reversible oracle. It flips the work bit for both inputs when the first table entry is one, then applies a controlled flip if the entries differ. The second flip reverses the first rule only on input one. The work qubit starts in the minus state so a flip contributes a sign. After H compares the input signs, only the input wire is measured. Predict the result for the complemented table before executing.'),
                    code('''from deutsch import make_oracle, deutsch
from qiskit.primitives import StatevectorSampler
sampler = StatevectorSampler(seed=30)
for left, right in [(0,0), (0,1), (1,0), (1,1)]:
    circuit = deutsch(make_oracle(left, right))
    result = sampler.run([circuit], shots=32).result()[0]
    counts = result.data.c.get_counts()
    print(left, right, counts)
    assert counts == {str(left ^ right): 32}'''),
                    md('Equal table entries give 32 zeros, even for two ones. Both signs reverse together in that case. The explicit construction reads the table to build test data. One query is counted only once the oracle is supplied. No hardware ran here.')])
        if i==len(studies)-1:
            cells.append(spreadsheet())
        cells.append(md(f'<a id="review"></a>\n\n## Return to the desk\n\n{s["prompt"]}\n\n<details><summary>Compare your explanation</summary><p>{s["answer"]}</p></details>\n\n'+' · '.join(nav)))
        save(s['file'],cells)


if __name__=='__main__':
    build()
