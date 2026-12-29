A credit officer needs to know whether a supplier can use the weekend line without a second approval. The draft quotes a real clause and says “permitted”. The signed page says “permitted **only after** approval”. Word overlap is high. The decision is wrong.

The current workflow is manual search, transcription, review and sign-off. We will isolate three failure points using fictional records. Can an extraction model rely on the wrong visual clue? Can a search retrieve the applicable version? Does the proposed answer preserve the condition and stay inside the assistant's authority? The output is a reproducible retrieval and abstention audit for a **draft-only** system. No model service or real customer files are needed.

@@
Before paying for a document model, design a failure it could pass unnoticed. Use two stylised image features. A stroke indicates that a checkbox is marked. A branch logo correlates with marked boxes in training. A later supplier changes stationery. The logo then predicts the opposite label. This tiny representation lets us isolate a shortcut without attributing the result to a real scanner or language.

Use a network with two inputs, eight hidden values and one output score. A row $x$ becomes $h=\tanh(xW+b)$, then $z=hv+c$. Here $W$ holds two rows of eight weights, $b$ shifts the hidden values, $v$ holds eight output weights and $c$ shifts the output. The nonlinear bend permits interactions. If all hidden weights start identically, the units may receive identical gradients. Use small random starting values and set biases to zero.

Reuse Project 3's logistic loss. For $n$ examples, the output slope per row is $r=(p-y)/n$. One hidden coordinate affects the score through its own output weight. Its local derivative through the bend is $1-h^2$, so the array of hidden slopes is $(rv^\top)\odot(1-h^2)$, where $\odot$ means multiply matching entries. Sum contributions over all rows for each bias. Premultiply by the input transpose for each weight. Compute every slope before changing any parameter.

Predict the difference between a random same-source test and a stationery change. Generate both tests **once**. Train a second model with the logo column suppressed. Compare both on identical rows. The loss history checks optimisation while the ablation checks dependence on the input.

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import expit
from desk import publish

def pages(seed, n, alignment):
    g = np.random.default_rng(seed)
    y = g.integers(0, 2, n)[:, None]
    signed = 2*y - 1
    stroke = signed + g.normal(0, .8, (n, 1))
    logo = signed * np.where(g.random((n, 1)) < alignment, 1, -1)
    return np.hstack([stroke, logo]), y

def train(x, y, seed):
    g = np.random.default_rng(seed)
    W, v = g.normal(0, .2, (2, 8)), g.normal(0, .2, (8, 1))
    b, c = np.zeros(8), 0.
    curve = []
    for _ in range(350):
        h = np.tanh(x @ W + b)
        z = h @ v + c
        assert z.shape == y.shape
        curve.append(np.mean(np.logaddexp(0, z) - y*z))
        r = (expit(z)-y)/len(y)
        hidden = (r @ v.T) * (1-h*h)
        W -= .12 * x.T @ hidden
        b -= .12 * hidden.sum(axis=0)
        v -= .12 * h.T @ r
        c -= .12 * r.sum()
    return lambda inputs: expit(np.tanh(inputs @ W + b) @ v + c), curve

x, y = pages(4, 600, .98)
tests = [pages(5, 500, .98), pages(6, 500, .02)]
quality = {}
fig, ax = plt.subplots(figsize=(7, 3))
for name, mask in [("Both clues", [1,1]), ("Stroke only", [1,0])]:
    outcomes = []
    for seed in range(5):
        predict, loss = train(x*mask, y, seed)
        assert loss[-1] < loss[0]
        outcomes.append([np.mean((predict(z*mask) > .5) == truth) for z, truth in tests])
    quality[name] = np.mean(outcomes, axis=0).tolist()
    print(name, "same and changed stationery", np.round(outcomes, 3))
    ax.plot(loss, label=name)
ax.set(xlabel="Full training passes, fifth seed", ylabel="Mean log loss")
ax.legend()
plt.show()
```

In the worked runs both clues give about 98% correct on matching stationery and 34% after the switch. Masking the logo leaves about 90% correct on changed stationery. The network can lower training loss by leaning on the more reliable training clue. That success can make the failure worse. Five starts measure sensitivity to initialisation while keeping documents fixed. They do not sample five independent banks. Audit independently collected templates, weak scans, handwriting, languages, layout and field-level monetary errors. The signal, vision and PyTorch studies extend this small example to pixels and learned representations.

@@
Now assume a reviewer has supplied **verified text**. This deliberate reset isolates retrieval from transcription. The synthetic clauses give an identifier, tenant, first effective day, exclusive end day, topic, normalised amount, approval condition and wording. Access to another tenant's exact match is never allowed. A document's mention of an amount does not authorise its use.

A simple baseline counts distinct matching words. The challenger weights uncommon words more. If $N$ eligible clauses contain a word in $d$ clauses, use $1+\log((1+N)/(1+d))$ as its weight. A ubiquitous word gets one. A rare term gets more. Multiply term counts by these weights and scale each vector to length one. Their dot product is then cosine similarity. A query with no known term has zero evidence. The [TF–IDF implementation](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) fits the vocabulary on the eligible corpus and transforms new queries in those same coordinates. This lexical method provides a reproducible baseline for the neural and hybrid alternatives in the studies.

```python
from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer

@dataclass(frozen=True)
class Clause:
    key: str
    tenant: str
    start: int
    end: int
    topic: str
    amount: int
    approval: bool
    text: str

docs = [
    Clause("W0","A",0,30,"weekend",5,False,"weekend supplier payout limit without approval"),
    Clause("W1","A",30,90,"weekend",4,True,"weekend supplier payout limit requires approval"),
    Clause("T1","A",0,90,"trade",8,False,"trade invoice limit without approval"),
    Clause("R1","A",0,90,"refund",1,True,"supplier refund requires approval"),
    Clause("W9","B",0,90,"weekend",9,False,"weekend supplier payout limit without approval")
]
def retrieve(query, tenant, day, weighted):
    eligible = [d for d in docs if d.tenant == tenant and d.start <= day < d.end]
    if not eligible:
        return None
    model = TfidfVectorizer(use_idf=weighted, binary=not weighted,
                            norm="l2" if weighted else None)
    matrix = model.fit_transform([d.text for d in eligible])
    scores = (matrix @ model.transform([query]).T).toarray().ravel()
    top = np.flatnonzero(np.isclose(scores, scores.max()))
    if len(top) != 1 or scores.max() == 0:
        return None
    return eligible[top[0]]

for day in (29, 30, 90):
    print(day, retrieve("weekend payout limit", "A", day, True))
assert retrieve("weekend", "A", 30, True).key == "W1"
assert retrieve("weekend", "C", 30, True) is None
```

Changing the day from 29 to 30 swaps W0 for W1. A stale file could give a fluent answer with the wrong authority. On day 90 the collection expires and the correct result is abstention. The toy search refits on every request so the boundary is visible. A production index needs reliable access partitions, versioned metadata and a second access check when showing the passage.

@@
Freeze a challenge set containing the same question on two dates, a rare phrase, an ambiguous query, an untranslated question and an empty corpus. A result must identify the controlling clause or explicitly decline when the evidence is inadequate. Report answerable retrieval separately from safe abstention. Write your prediction for the bare word “approval”. Normalisation can break a tie in favour of a short passage even when the request is ambiguous.

The test below adds an independently specified topic from a structured request. This is extra information, so report it as a separate control. A request without a topic goes to a person. Compare the proposed fields against the record at the moment of use. The checker accepts a draft only. A payment instruction lies outside its authority even when all amounts agree.

```python
cases = [
    ("weekend supplier limit", 29, "weekend", "W0"),
    ("weekend payout", 30, "weekend", "W1"),
    ("invoice", 45, "trade", "T1"),
    ("refund", 45, "refund", "R1"),
    ("approval", 45, None, None),
    ("كم سقف الدفع", 45, "weekend", None),
    ("weekend payout", 90, "weekend", None)
]

def accept(clause, request_topic, proposed, day, tenant="A"):
    if clause is None or clause.tenant != tenant or not clause.start <= day < clause.end:
        return False
    if request_topic is None or request_topic != clause.topic:
        return False
    return proposed == (clause.key, clause.amount, clause.approval, "draft")

audit = {}
for weighted in (False, True):
    correct, false_answers, controlled_errors = 0, 0, 0
    for query, day, topic, expected in cases:
        hit = retrieve(query, "A", day, weighted)
        key = hit.key if hit else None
        correct += int(expected is not None and key == expected)
        false_answers += int(expected is None and key is not None)
        safe_key = key if hit and topic == hit.topic else None
        controlled_errors += int(safe_key != expected)
        print(weighted, query, "raw", key, "controlled", safe_key, "reference", expected)
    audit[str(weighted)] = [correct, false_answers, controlled_errors]

current = retrieve("weekend", "A", 45, True)
probes = [("W1",4,True,"draft"), ("W1",4,False,"draft"),
          ("W1",40,True,"draft"), ("W1",4,True,"pay")]
verdicts = [accept(current, "weekend", draft, 45) for draft in probes]
assert verdicts == [True, False, False, False]
assert not accept(current, "weekend", probes[0], 95)
publish(6, dict(accuracy=quality, search=audit, control_probes=verdicts),
        "Limit the trial to officer-reviewed drafts. Check amount, units, expiry and "
        "the approval condition. Route uncertain documents to a named reviewer.")
```

The unweighted method ties on “approval” and declines. Weighted search selects R1, the short refund clause. The absent topic stops it. Report the extra raw false answer even when the final check catches it.

The checker assumes that the service supplied an authentic clause and that structured amounts are already in millions of AED. A field mismatch can be detected. A shared error in the source record and answer cannot. A clause that permits something only after approval is also different from evidence that approval occurred. Inspect the trace before drawing a conclusion about the final text. [Attention](https://arxiv.org/abs/1706.03762) mixes contextual representations and [retrieval-augmented generation](https://arxiv.org/abs/2005.11401) conditions a generator on retrieved material. Neither paper guarantees correctness on these documents. There is no generative model in this local comparator.

**Independent review.** Add a second language with a qualified reviewer. Define what correct abstention means separately for each language and for unanswerable questions. Explain how a system could pass every current probe while failing a customer.

<details><summary>Worked critique</summary>The Arabic test currently treats lack of lexical access as grounds for escalation. It measures routing under a known limitation. It does not establish language quality. A correct translation with the wrong unit or an expired authorisation could evade the four probes. Have reviewers label equivalent questions against signed versions and score answerable coverage, critical field errors, false answers and manual workload by language.</details>

You can separate extraction, access, retrieval, grounded fields and authorisation. Next ask whether acting on a correct record would actually improve a customer's outcome.
