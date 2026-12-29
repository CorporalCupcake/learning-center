# Does the cited rule support the answer?

A colleague suggests adding a language model after retrieval. Its draft says, “A token receipt can fund the payment on notice.” It cites T2, a current policy. T2 actually requires settlement. One missing condition changes the bank’s exposure.

Build a small model of how context affects a prediction, then test drafts from a fictional evaluation log. Keep three questions separate. Did we retrieve the right evidence? Does it support the entire claim? Is the resulting action within the reviewer’s authority?

## From a token to a prediction

Read “the receipt can fund a payment” and “the receipt **cannot** fund a payment”. The shared words help you find the subject. One short piece reverses the decision. Imagine a reader looking back at earlier pieces of text and deciding which information to carry forward.

A language model divides text into pieces called **tokens**, which might be words or parts of words. Here “token” means a unit of text. The payment token in the bank’s ledger is a separate object. The model represents each text piece with a list of numbers, a vector like the ones in Workshop 09, but learned from examples.

Imagine completing “wait until …”. If training text often continues with “settlement”, the model can learn to give that piece more probability. It chooses a piece, adds it to the text and predicts again. A fluent answer can still invent a condition. This is a **hallucination** when it presents an unsupported invention as fact.

<details><summary>How do we get from the risk model to a neural network?</summary>
<p>Take two inputs, 1 for payment and 1 for settlement. Add them and subtract 1.5. Both present gives 0.5, just one gives −0.5. Keep positive results and replace negative ones with zero. This simple unit now sends a signal only when both clues appear. The clipping step is a nonlinear activation, often called ReLU.</p>
<p>A layer runs many such units. A later layer can use the clues those units have combined. This is a neural network. Without a nonlinear step, successive weighted sums and offsets collapse into another weighted sum and offset. To train the layers, trace how a change in each weight affects the final penalty through the steps in between. Computing those slopes backwards is backpropagation. The optimiser uses them to update the weights, as in Workshop 06.</p>
</details>

### Trace one reader by hand

Suppose we care about both payment and settlement. Give each a 1, so the request is `(1, 1)`. The current passage T2 matches both and says “wait”. The expired T1 matches only payment and says “allow”. We deliberately let the expired version back in to see the consequence.

| Passage | Match coordinates | Multiply and add | Message to carry |
|---|---|---|---|
| T2 | (1, 1) | 1 × 1 + 1 × 1 = 2 | −1 for wait |
| T1 | (1, 0) | 1 × 1 + 1 × 0 = 1 | +1 for allow |

The request is the **query**. A passage’s match coordinates are its **key**. The message we carry from it is its **value**. A single **attention head** computes a weighted combination of the values. We chose those numbers for teaching. Actual transformer models learn many such transformations, and a value is usually a vector.

1. Divide the two matches by √2 because we used two coordinates. You get about 1.414 and 0.707.
2. Subtract the larger score from both, giving 0 and −0.707. Applying `exp` gives 1 and approximately 0.493. Subtracting the same number multiplies both exponential values by the same factor, which cancels at the next step.
3. Divide each by their sum, 1.493. T2 gets about 0.670 and T1 gets 0.330. Turning scores into these positive shares is called **softmax**.
4. Mix the messages. The result is 0.670 × (−1) + 0.330 × 1 = −0.340. It leans towards “wait”. Predict what three copies of T1 would do before running the cell.

<details><summary>How does a model learn those numbers?</summary>
<p>Suppose the next text piece in a training example is “wait”. If the model gave it a 10% chance, its penalty is about 2.30. If it gave it a 50% chance, the penalty falls to 0.69. This penalty is the negative natural logarithm of the probability assigned to the observed piece. Written <code>−log(p)</code>, p is that probability and the minus sign turns the logarithm into a nonnegative cost. Training adjusts weights in directions that reduce this cost across examples. Predicting typical text well cannot certify that a source is current.</p>
</details>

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

### Which part should change when the policy changes?

| What the reviewer sees | First change to test | Why |
|---|---|---|
| T1 appears after it expired | Filter the evidence by date and rebuild the search index | Retrieval-augmented generation (RAG) supplies current text at answer time |
| T2 is present, but the answer omits its identifier | Request the ID in a structured response and validate it | A prompt changes the instructions for this request |
| Across many current policies the model still mishandles exceptions | Collect checked examples and compare a fine-tuned model on unseen cases | Fine-tuning changes learned weights and needs a fresh evaluation |

A **transformer** uses attention and learned layers repeatedly to update token representations. Its **context window** limits how many tokens it can consider together. Check the actual input. A long document may have pushed the qualifying words out of view. During **pretraining** the model learns broad text patterns. Later training can teach it to follow instructions. Neither step tells it that the bank changed T2 this morning.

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

<details><summary>Could attention give the most weight to the correct clause and still produce a wrong answer?</summary>
<p>Yes. Attention combines information. An answer can still omit the requirement to settle first. Check the proposed conclusion against both the source condition and the recorded event.</p>
</details>

**Move on when** you can explain one attention calculation, distinguish a reference from supporting evidence and challenge a claim of perfect answer quality. Defer training a large model until you have shown what the simpler baseline cannot do.

**Decision note.** Name one task you would keep deterministic, one task you would test with generation and the measurement that would justify the difference.

**Mental model.** A model combines clues to predict text. A separate evidence check must establish whether the actual case satisfies the condition in the cited rule.
