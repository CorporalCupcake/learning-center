# Which policy can the reviewer actually use?

Six alerts are waiting. A reviewer asks whether a token receipt can fund a payment. An old policy says yes and the new one says no. A fast, plausible answer from the wrong version would undo the controls you put around the cash ladder.

Your first deliverable is a **retriever**. It must find an applicable passage before any text is drafted. You will compare two ranking methods and test whether either can recognise a question the collection cannot answer.

## Start with evidence you can inspect

Assume today is day 12. Policy dates use a closed start and an open end. A row ending on day 10 is already invalid on day 10. Access depends on the reviewer’s job. Make both checks before ranking so an unavailable passage can never enter the draft context.

A document is usually divided into passages called chunks. Here each row carries one rule, its scope and its identifier. Cutting “until settlement” into a different chunk would reverse the apparent meaning of the first payment rule. Keep a condition with the instruction it qualifies.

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

## Build a baseline before buying a language model

Take the query “token settlement”. The current T2 clause has seven distinct words after removing “a”. Both query words occur in T2. A longer clause has more chances to match by accident, so we scale that overlap by the sizes of both word sets.

First imagine a column for every different word. Put a 1 in a column when the word is present and a 0 otherwise. That ordered list is a **vector**. Multiplying matching columns and adding gives one point per shared word. This operation is the **dot product**. The length of a vector is the square root of the sum of the squared entries. For a list of zeros and ones, that is just the square root of the number of ones.

| Quantity | For this query and T2 |
|---|---|
| Shared words | 2 |
| Lengths multiplied | √2 × √7 = √14 ≈ 3.742 |
| Scaled overlap | 2 ÷ 3.742 ≈ 0.535 |

Dividing the dot product by both lengths gives **cosine similarity**. Identical nonempty word sets score one. Disjoint sets score zero. A zero-length input has no direction, so this implementation returns zero by convention. In the code `a` and `b` store the two sets of coordinates and `norm` is their length product.

A search for “repeat message” has no literal overlap with “duplicate notice”. An **embedding** represents a passage with coordinates so related terms can be close. In a trained encoder those coordinates are learned from examples. For this experiment hand-assign three coordinates, one for each business concept. You can inspect exactly why a match succeeds. This tiny model has no way to learn new meanings or distinguish “can” from “cannot”.

Look at the second concept group below. “Repeat message” contributes two matches to it. D1 also contributes two, “duplicate” and “identifier”. Both concept vectors are `(0, 2, 0)`. Their dot product is 4 and their lengths multiply to 4. They score 1 by concept even though they share no literal word. That is a benefit for synonyms and a risk if we erase a distinction the reviewer needs.

```python
import re
from collections import Counter
from math import sqrt

def words(text):
    return set(re.findall(r"[a-z]+", text.lower())) - {"a", "the", "on", "for"}

groups = [
    {"token", "payment", "settlement", "redeem", "coin"},
    {"duplicate", "repeat", "identifier", "message"},
    {"late", "delayed", "line", "treasury", "liquidity"},
]

def vector(text, semantic):
    tokens = words(text)
    if semantic:
        return {i: len(tokens & group) for i, group in enumerate(groups)}
    return Counter(tokens)

def similarity(q, text, semantic=False):
    a, b = vector(q, semantic), vector(text, semantic)
    norm = sqrt(sum(x*x for x in a.values()) * sum(x*x for x in b.values()))
    return sum(v * b.get(k, 0) for k, v in a.items()) / norm if norm else 0

def retrieve(q, weight, cutoff=0.15):
    scores = {key: (1-weight)*similarity(q, text) + weight*similarity(q, text, True)
              for key, text in visible.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= cutoff else None
```

A weight of 0.5 gives both signals equal influence. It is a design choice. A similarity of 0.8 does not mean an 80% chance that the answer is right.

## Separate retrieval failure from answer failure

Define the expected source before running the search. A blank target means the reviewer should receive no suggestion. Count the two kinds of success separately. A system that returns nothing can look excellent on irrelevant questions.

```python
checks = [("token settlement", "T2"), ("repeat message", "D1"),
          ("delayed liquidity", "L1"), ("identifier check", "D1"),
          ("holiday opening hours", None), ("new card fee", None)]

def evaluate(weight, examples):
    good = false_return = 0
    for query, expected in examples:
        got = retrieve(query, weight)
        print(query, "→", got)
        good += int(expected is not None and got == expected)
        false_return += int(expected is None and got is not None)
    return good, false_return

literal = evaluate(0, checks)
hybrid = evaluate(0.5, checks)
assert literal == (2, 0) and hybrid == (4, 0)
```

## Would the same request work in Arabic?

A colleague asks about a duplicate notice using “إشعار مكرر”. You expect D1. Look at the words that reach the retriever before changing the threshold.

```python
for request in ("repeat message", "إشعار مكرر"):
    print(request, "→", sorted(words(request)), "→", retrieve(request, 0.5))
```

The pattern `[a-z]+` keeps only English letters. The Arabic request reaches the ranker as an empty set. Accepting Arabic characters would preserve the words, but our English-only dictionary would still need a way to connect them to D1. Compare approved translations and multilingual retrieval on matched requests. Test numbers, negation, local wording and mixed scripts with a fluent reviewer. Record when the system should refer an unsupported language.

## Challenge the design

A colleague types “repeat card fee”. Predict the result before trying it. There is no card-fee clause. Try adding your own question about a different topic that happens to share one of the words in the concept groups. Find a threshold that rejects it and check which legitimate paraphrases you lose. If none works, explain what information the ranker lacks.

```python
probe = "repeat card fee"
for threshold in (0.15, 0.4, 0.6):
    print(threshold, retrieve(probe, 0.5, threshold),
          retrieve("repeat message", 0.5, threshold))
metrics = dict(answerable=4, literal_hits=literal[0], hybrid_hits=hybrid[0],
               unrelated_returns=hybrid[1], unsupported_probe_returned=bool(retrieve(probe, 0.5)))
```

<details><summary>Compare your failure analysis</summary><p>The two queries point along the same concept axis and have no exact overlap. Both score 0.5. Raising the threshold removes both together. Put the product scope on each passage and ask for it when ambiguous. Test this proposal on new examples. The six initial checks helped design the approach and cannot serve as independent validation.</p></details>

<details><summary>A clause scores 1 on concepts. Can the reviewer rely on it?</summary>
<p>That tells you the directions of two simplified vectors agree. The vector omits negation, dates and permissions. Check which version is eligible, then read the condition that actually permits or prevents the action.</p>
</details>

**Move on when** you can explain how an authorised passage can still be irrelevant and show one failure that a score threshold cannot fix. Leave vector database tuning for a collection large enough to require it.

**Decision note.** Which method should feed a draft, what must be filtered first and which new question would block your release?

**Mental model.** Eligibility determines which evidence may enter the search. Similarity ranks what remains, and a reviewer still needs to check that the passage answers the question.
