# Does the cited rule support the answer?

A colleague suggests adding a language model after retrieval. Its draft says, “A token receipt can fund the payment on notice.” It cites T2, a current policy. T2 actually requires settlement. One missing condition changes the bank’s exposure.

Build a small model of how context affects a prediction, then test drafts from a fictional evaluation log. Keep three questions separate. Did we retrieve the right evidence? Does it support the entire claim? Is the resulting action within the reviewer’s authority?

## From a token to a prediction

A language model breaks text into tokens and assigns a vector to each token. At a given position, an attention head makes a **query** about what context is useful. Earlier positions expose **keys** for matching and **values** carrying information. A dot product scores each match. A softmax turns the scores into positive weights that sum to one.

A transformer learns these projections from examples. During next-token training, the loss for the observed token is $-\log p$. Predicting the correct token with probability 0.1 costs about 2.30 units of loss. Raising that probability to 0.5 cuts the loss to 0.69. Gradients adjust the parameters to make observed continuations more likely. The training target alone cannot certify a source’s authority.

Here is one deliberately small attention head. Two coordinates represent relevance to the payment and to settlement. A value of +1 favours “allow” and −1 favours “wait”. In an actual model the values would be learned vectors, with many heads, layers and an output projection. The signed summary below is a teaching device.

```python
from math import exp, sqrt

def attend(query, entries):
    scores = [sum(q*k for q, k in zip(query, key)) / sqrt(len(query))
              for label, key, value in entries]
    # Subtract a common maximum to keep the exponentials in range.
    masses = [exp(score - max(scores)) for score in scores]
    weights = [m / sum(masses) for m in masses]
    signal = sum(w * row[2] for w, row in zip(weights, entries))
    return [round(w, 3) for w in weights], round(signal, 3)

current = ("T2", (1, 1), -1)
expired = ("T1", (1, 0), 1)
print(attend((1, 1), [current, expired]))
print(attend((1, 1), [current, expired, expired, expired]))
print(attend((1, 1), [current]))
```

Scaling by the square root of the dimension limits score growth as more coordinates are added. With one copy of each passage, the current one receives roughly two thirds of the weight. Repeating the expired passage can reverse the sign. More context can amplify a mistake. In a system that retrieves passages before generating text, often called **RAG**, enforce date and access conditions before constructing that context.

## Evaluate the complete claim

A text answer can contain several claims. Use a structured intermediate result for the narrow decision a reviewer needs. A rule identifier, the event status and the proposed conclusion travel together. A deterministic check can then constrain a statement to what the rule permits.

These are recorded example outputs. Each row holds the event status at decision time, the gold conclusion agreed by a reviewer, the draft conclusion and its citation. The status “settled” establishes eligibility for this exercise only. No action is authorised by the draft.

```python
# A missing gold answer means there is insufficient evidence.
log = [
    ("notice",  "wait",     "eligible", "T2"),
    ("settled", "eligible", "eligible", "T2"),
    ("notice",  "wait",     "wait",     "T1"),
    ("unknown", None,       "wait",     "T2"),
    ("notice",  "wait",     "wait",     "T2"),
    ("settled", "eligible", None,       None),
]

def cited(status, answer, reference):
    return answer if reference == "T2" else None

def supported(status, answer, reference):
    rule = {"notice": "wait", "settled": "eligible"}
    if status in rule and answer == rule[status]:
        return cited(status, answer, reference)
    return None

def audit(check, rows):
    correct = wrong = referrals = 0
    for status, gold, answer, reference in rows:
        returned = check(status, answer, reference)
        if returned is None:
            referrals += 1
        elif returned == gold:
            correct += 1
        else:
            wrong += 1
    return correct, wrong, referrals

loose = audit(cited, log)
strict = audit(supported, log)
print("Supported, unsafe, referred", loose, strict)
assert loose == (2, 2, 2) and strict == (2, 0, 4)
```

The strict rule returns two useful answers on five answerable cases. Reporting 100% correctness on returned answers alone hides three missed opportunities. A deterministic template could produce all five conclusions for the known statuses without drafting any prose. Count that baseline. Specify which remaining work actually requires generation, such as summarising free-text evidence for review.

## Test a policy change yourself

The desk adds a new status, “reversed”. An earlier settlement has been undone. A reversal must be referred to a person. Add a second example in which the draft’s answer is right but its source is expired. Write your prediction for the counts before evaluating the two checks. Then estimate how many review minutes the stricter policy costs if each additional referral takes four minutes.

```python
extension = [("reversed", None, "eligible", "T2")]
# Append your expired-source case here, then run the checks.
for check in (cited, supported):
    print(check.__name__, audit(check, log + extension))

metrics = dict(cases=len(log), answerable=sum(row[1] is not None for row in log),
               citation_only_errors=loose[1], supported_answers=strict[0],
               unsupported_answers=strict[1], human_referrals=strict[2])
```

<details><summary>Check your estimate</summary><p>Try a settled event with “eligible” and T1. Both checks refer it. On the eight cases, citation alone gives two correct answers, three unsafe answers and three referrals. The strict check gives two correct answers, zero unsafe answers and six referrals. The extra three referrals cost twelve minutes. Preventing unsafe answers may justify that time. A simpler rules engine still deserves a comparison.</p></details>

**Move on when** you can explain one attention calculation, distinguish a reference from supporting evidence and challenge a claim of perfect answer quality. Defer training a large model until you have shown what the simpler baseline cannot do.

**Decision note.** Name one task you would keep deterministic, one task you would test with generation and the measurement that would justify the difference.
