# Which policy can the reviewer actually use?

Six alerts are waiting. A reviewer asks whether a token receipt can fund a payment. An old policy says yes and the new one says no. A fast, plausible answer from the wrong version would undo the controls you put around the cash ladder.

Before anyone drafts an answer, find the passage a reviewer is allowed to rely on. The component that searches for evidence is a **retriever**. You will use scikit-learn to build one, improve it with approved wording and find a question it should leave unanswered.

## Start with evidence you can inspect

Assume today is day 12. Policy dates use a closed start and an open end. A row ending on day 10 is already invalid on day 10. Access depends on the reviewer’s job. Make both checks before ranking so an unavailable passage can never enter the draft context.

A document is usually divided into passages called chunks. Here each row carries one rule, its scope and its identifier. If T2 ends before “until settlement”, a reader may interpret a temporary restriction as a permanent one. Keep a condition with the instruction it qualifies.

```python
# ID, first valid day, end day, audience, text
clauses = [
    ("T1", 1, 10, "ops", "token receipt can fund a payment on notice"),
    ("T2", 10, 99, "ops", "token receipt cannot fund a payment until settlement"),
    ("D1", 1, 99, "ops", "duplicate notice requires one event identifier check"),
    ("L1", 1, 99, "ops", "late cash receipt requires a treasury line check"),
    ("X1", 1, 99, "desk", "token receipt payment treasury exception for desk only"),
    ("L2", 15, 99, "ops", "late cash receipt requires a separate buffer"),
]

def eligible(day, role):
    return {key: text for key, start, end, team, text in clauses
            if start <= day < end and team == role}

visible = eligible(12, "ops")
print(visible)
assert set(visible) == {"T2", "D1", "L1"}
assert "T1" in eligible(9, "ops") and "T1" not in eligible(10, "ops")
```

## What makes a passage look relevant?

Search for “token settlement”. Both words occur in T2. After dropping the single letter “a”, T2 has seven distinct words. Give each word its own column. Put 1 where the word is present and 0 elsewhere.

| Text | token | receipt | cannot | fund | payment | until | settlement |
|---|---:|---:|---:|---:|---:|---:|---:|
| Query | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| T2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

The ordered row of numbers is a **vector**. Multiply matching columns and add the products. Here only the first and last columns contribute, giving 1 + 1 = 2. This is the **dot product**.

Long passages have more opportunities to match by accident. To compare directions, divide the overlap by the lengths of both rows. A vector’s length is the square root of the sum of its squared entries. For zeros and ones, just count the ones and take the square root.

- Query length is √2. T2 length is √7. Their product is √14 ≈ 3.742.
- The scaled overlap is 2 ÷ 3.742 ≈ **0.535**. This is **cosine similarity**. Identical nonempty word sets score one. Disjoint sets score zero.

### Build the search index with scikit-learn

The word “receipt” appears in two eligible clauses. “Settlement” appears only in T2. It distinguishes T2 more clearly. A common search strategy weights words by how often they occur within a passage and how rare they are across passages. This is **term frequency–inverse document frequency**, or **TF-IDF**.

Fit [TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html) on the three visible passages. A colleague claims the word “check” alone will identify D1. Before running this search, look for another rule that could win. Then make the question more specific.

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ids = list(visible)
documents = list(visible.values())
index = TfidfVectorizer()
passages = index.fit_transform(documents)
for question in ("token settlement", "check", "identifier check"):
    query = index.transform([question])
    scores = cosine_similarity(query, passages)[0]
    print(question, dict(zip(ids, scores.round(3).tolist())))
```

The weighted “token settlement” score rises to about 0.551. Both query words are distinctive. The shared word “receipt” gets less weight in T2. “Check” alone slightly favours L1. Adding “identifier” puts D1 first. A small score advantage on a vague question gives the reviewer good reason to ask for clarification.

| Call | What it does in this project |
|---|---|
| `fit_transform(documents)` | Learn a vocabulary and weights from eligible passages, then store one row per passage. |
| `transform([question])` | Reuse those columns and weights for one question. Fitting on the question again would change what the columns mean. |
| `cosine_similarity(query, passages)[0]` | Take the first query’s row of scores in the same order as the passage IDs. |

If a policy expires, the reviewer’s role changes or a new version arrives, repeat the eligibility check and rebuild this small index. A production index may be shared, but the service must enforce access and validity for the actual request.

### Repair a stale index yourself

On day 15 a new buffer rule, L2, takes effect. Our search still uses the day 12 index. A different team also has a private exception. **Build a fresh search for each request** in the small exercise below. Return the best eligible ID or `None` if there are no visible documents or no matching words. This is a literal search, before adding synonyms.

Use `eligible(day, role)` for the ID-to-text mapping. Initialise a fresh vectorizer inside the function so the original day 12 index remains intact. Use the three calls above, `scores.max()` for the best score and `scores.argmax()` for its position. Dictionary keys and values appear in matching order.

```python
def find_policy(question, day, role):
    return None  # Replace with your request-specific search.

cases = [("separate buffer", 12, "ops", None), ("separate buffer", 15, "ops", "L2"),
         ("desk exception", 15, "ops", None), ("desk exception", 15, "desk", "X1"),
         ("token", 9, "ops", "T1"), ("token", 10, "ops", "T2"),
         ("token", 12, "unassigned", None)]
failures = []
for question, day, role, expected in cases:
    got = find_policy(question, day, role)
    if got != expected:
        failures.append((question, day, role, expected, got))
print("Question, day, role, expected, returned", failures or "all checks passed")
```

<details><summary>Worked solution and debugging hints</summary>
<pre>def find_policy(question, day, role):
    visible_now = eligible(day, role)
    if not visible_now:
        return None
    fresh = TfidfVectorizer()
    rows = fresh.fit_transform(visible_now.values())
    scores = cosine_similarity(fresh.transform([question]), rows)[0]
    return list(visible_now)[scores.argmax()] if scores.max() &gt; 0 else None</pre>
<p>If a meaningless request returns the first policy, check the zero-score case. If day 15 still misses L2, check which passages you fitted. If an unassigned role causes an empty-vocabulary error, handle the empty mapping before fitting. This small check diagnoses version and access mistakes. A larger system could cache indexes by role and version.</p>
</details>

## Diagnose a missed paraphrase

A reviewer asks about a “repeat message”. D1 says “duplicate notice”. Neither query word has a column, so the query row is all zeros. Mathematically that row has no direction. The library scores it zero against every passage.

Try an approved glossary. Search twice, first with the original words and then with approved alternatives. If the original gives 0 and the rewrite gives 0.570, an equal blend gives 0.5 × 0 + 0.5 × 0.570 = **0.285**. That is a ranking score. It carries no promise of 28.5% correctness.

```python
words = index.build_analyzer()
aliases = {"repeat": "duplicate", "message": "notice",
           "delayed": "late", "liquidity": "cash"}

def rank(question, weight, glossary):
    rewritten = " ".join(glossary.get(word, word) for word in words(question))
    requests = index.transform([question, rewritten])
    direct, revised = cosine_similarity(requests, passages)
    return (1 - weight) * direct + weight * revised

def retrieve(question, weight, cutoff=0.15, glossary=aliases):
    scores = rank(question, weight, glossary)
    best = scores.argmax()
    return ids[best] if scores[best] >= cutoff else None

for weight in (0, 0.5, 1):
    print(weight, rank("repeat message", weight, aliases).round(3), retrieve("repeat message", weight))
```

The analyzer splits text the same way the index did. `weight` controls how much the rewrite matters. `argmax()` picks the position of the largest score. A minimum score lets us decline to suggest a passage, including when all scores are zero at our positive cutoff. A tie otherwise favours the first passage here. A reviewer should see competing evidence when authority is unclear.

<details><summary>Would an embedding model remove the need for the glossary?</summary>
<p>A trained text encoder can learn vectors, called embeddings, that place paraphrases close together even when they share no words. Our second search still matches words after explicit replacements. Both approaches can confuse “can” with “cannot”. Compare each approach on the same authorised passages and unseen queries before changing systems.</p>
</details>

## Test retrieval separately from answer quality

Set an expected source for each question before searching. A blank target means the collection has no answer. Count correct sources and inappropriate suggestions separately. Returning nothing would look perfect on unanswered questions alone.

```python
checks = [("token settlement", "T2"), ("repeat message", "D1"),
          ("delayed liquidity", "L1"), ("identifier check", "D1"),
          ("holiday opening hours", None), ("new card fee", None)]

def evaluate(weight, examples, glossary=aliases):
    good = false_return = 0
    for question, expected in examples:
        got = retrieve(question, weight, glossary=glossary)
        print(question, "→", got)
        good += int(expected is not None and got == expected)
        false_return += int(expected is None and got is not None)
    return good, false_return

literal = evaluate(0, checks)
hybrid = evaluate(0.5, checks)
assert literal == (2, 0) and hybrid == (4, 0)
```

The blended search found four of four relevant passages, up from two of four. Both declined the two unrelated questions. We used these examples to design the glossary, so the result tells us little about new requests.

## Add a language and test the failure mode

A colleague asks “إشعار مكرر”. Before changing the cutoff, inspect the tokens and the number of nonzero coordinates, `nnz`. Can the index represent this request?

```python
request = "إشعار مكرر"
print(words(request), "recognised coordinates", index.transform([request]).nnz)
```

The analyzer retained the Arabic words. The English vocabulary recognises neither. For this exercise the reviewer approves “إشعار” as “notice” and “مكرر” as “duplicate”. **Your turn.** Put both pairs in `translations`. Test the Arabic and mixed-language requests, then rerun the original six checks. Look for a new false suggestion as well as a recovered answer.

```python
translations = {}  # Add the two approved word mappings.
trial = {**aliases, **translations}
language_cases = [(request, "D1"), ("duplicate إشعار", "D1")]
language_hits, _ = evaluate(0.5, language_cases, trial)
print("Both recovered" if language_hits == 2 else "Inspect the rewritten words and vocabulary.")
assert evaluate(0.5, checks, trial) == hybrid
```

<details><summary>Check the glossary and its limits</summary>
<p>Try <code>translations = {"إشعار": "notice", "مكرر": "duplicate"}</code>. Both requests now return D1. The mixed request already had one useful English word. Test dates, numbers, negation and other scripts with a fluent reviewer before relying on broader language coverage.</p>
</details>

## Challenge the release

A customer asks about a “repeat message about a card fee”. D1 addresses payment notices. The collection has no card-fee policy. Try to suppress only the unrelated match by changing the threshold.

```python
probe = "repeat message about a card fee"
for threshold in (0.15, 0.25, 0.30):
    print(threshold, retrieve(probe, 0.5, threshold),
          retrieve("repeat message", 0.5, threshold))
metrics = dict(answerable=4, literal_hits=literal[0], hybrid_hits=hybrid[0],
               scope_checked=not failures, language_hits=language_hits, unrelated_returns=hybrid[1],
               unsupported_probe_returned=bool(retrieve(probe, 0.5)))
```

<details><summary>Why does the threshold reject both together?</summary>
<p>The extra card-fee words have no columns. The two requests produce identical vectors, so both score about 0.285. Raising the cutoff to 0.30 removes the valid paraphrase as well. Ask for product scope when ambiguous and filter by that scope. Test the change on fresh questions before release.</p>
</details>

<details><summary>A clause scores 1. Can the reviewer rely on it?</summary>
<p>The query and the passage point in the same direction under this representation. Dates, permissions and the event that permits the action require separate checks. Workshop 10 tests a draft that cites the correct document and still reverses its meaning.</p>
</details>

**Move on when** you can fit an index on eligible evidence, inspect a missing match and show why changing the cutoff cannot repair a missing distinction. Leave vector database tuning for a collection large enough to require it.

**Decision note.** Which method should feed a draft, what must be filtered first and which new question would block your release?

**Mental model.** Eligibility determines which evidence may enter the search. Similarity ranks what remains, and a reviewer still needs to check that the passage answers the question.
