# Does the cited rule support the answer?

A colleague suggests adding a language model after retrieval. Its draft says, “A token receipt can fund the payment on notice.” It cites T2, a current policy. T2 actually requires settlement. One missing condition changes the bank’s exposure.

Diagnose how duplicated evidence can skew a prediction. Then use JSON Schema to check drafts from a fictional model log and decide which ones a reviewer should see. Keep three questions separate. Did we retrieve the right evidence? Does it support the entire claim? Is the resulting action within the reviewer’s authority?

## From a token to a prediction

Read “the receipt can fund a payment” and “the receipt **cannot** fund a payment”. The shared words help you find the subject. One short piece reverses the decision. Imagine a reader looking back at earlier pieces of text and deciding which information to carry forward.

A language model divides text into pieces called **tokens**, which might be words or parts of words. Here “token” means a unit of text. The payment token in the bank’s ledger is a separate object. The model represents each text piece with a list of numbers, a vector like the ones in Workshop 09, but learned from examples.

Imagine completing “wait until …”. If training text often continues with “settlement”, the model can learn to give that piece more probability. It chooses a piece, adds it to the text and predicts again. A fluent answer can still invent a condition. This is a **hallucination** when it presents an unsupported invention as fact.

<details><summary>How do we get from the risk model to a neural network?</summary>
<p>Take two inputs, 1 for payment and 1 for settlement. Add them and subtract 1.5. Both present gives 0.5, just one gives −0.5. Keep positive results and replace negative ones with zero. This simple unit now sends a signal only when both clues appear. The clipping step is a nonlinear activation, often called ReLU.</p>
<p>A layer runs many such units. A later layer can use the clues those units have combined. This is a neural network. Without a nonlinear step, successive weighted sums and offsets collapse into another weighted sum and offset. To train the layers, trace how a change in each weight affects the final penalty through the steps in between. Computing those slopes backwards is backpropagation. The optimiser uses them to update the weights, as in Workshop 06.</p>
</details>

### Can duplicate evidence change the answer?

Suppose we care about both payment and settlement. Give each a 1, so the request is `(1, 1)`. The current passage T2 matches both and says “wait”. The expired T1 matches only payment and says “allow”. We deliberately let the expired version back in to see the consequence.

| Passage | Match coordinates | Multiply and add | Message to carry |
|---|---|---|---|
| T2 | (1, 1) | 1 × 1 + 1 × 1 = 2 | −1 for wait |
| T1 | (1, 0) | 1 × 1 + 1 × 0 = 1 | +1 for allow |

The request is the **query**. A passage’s match coordinates are its **key**. The message we carry from it is its **value**. A single **attention head** computes a weighted combination of the values. We chose those numbers for teaching. Actual transformer models learn many such transformations, and a value is usually a vector.

1. Divide the two matches by √2 because we used two coordinates. You get about 1.414 and 0.707.
2. Turn these scores into positive weights with the exponential function. Its values are about 4.11 and 2.03. The larger score gets more weight.
3. Divide each by their sum, about 6.14. T2 gets about 0.670 and T1 gets 0.330. Turning scores into these positive shares is called **softmax**.
4. Mix the messages. The result is 0.670 × (−1) + 0.330 × 1 = −0.340. It leans towards “wait”. Predict what three copies of T1 would do before running the cell.

<details><summary>How does a model learn those numbers?</summary>
<p>Suppose the next text piece in a training example is “wait”. If the model gave it a 10% chance, its penalty is about 2.30. If it gave it a 50% chance, the penalty falls to 0.69. This penalty is the negative natural logarithm of the probability assigned to the observed piece. Written <code>−log(p)</code>, p is that probability and the minus sign turns the logarithm into a nonnegative cost. Training adjusts weights in directions that reduce this cost across examples. Predicting typical text well cannot certify that a source is current.</p>
</details>

A bad document import duplicated T1. How many copies would reverse the signal? Use [SciPy’s softmax](https://docs.scipy.org/doc/scipy/reference/generated/scipy.special.softmax.html) to diagnose the problem. `@` asks NumPy to multiply and sum matching entries. The first use combines each key with the query. The second mixes the values using the resulting weights. These small numbers illustrate one calculation inside a model. You can run a full model later in the workshop.

```python
import numpy as np
from scipy.special import softmax

query = np.array([1, 1])
for copies in (0, 1, 2, 3, 4):
    keys = np.array([[1, 1]] + [[1, 0]] * copies)
    values = np.array([-1] + [1] * copies)
    weights = softmax((keys @ query) / np.sqrt(query.size))
    print(copies, "expired copies · weight on T2", round(float(weights[0]), 3),
          "· signal", round(float(weights @ values), 3))
```

At three copies T2 still beats each old entry individually, but together the expired entries outweigh it. Scaling by the square root of the number of coordinates helps keep scores from growing with that number. It cannot tell which passage is valid. Even removing exact duplicates would leave one expired document in view. Filter by date and access first.

A system that retrieves passages before generating text uses **retrieval-augmented generation (RAG)**. The first step determines which evidence reaches the model. The next step must still preserve the rule’s conditions.

### Which part should change when the policy changes?

| What the reviewer sees | First change to test | Why |
|---|---|---|
| T1 appears after it expired | Filter the evidence by date and rebuild the search index | Retrieval-augmented generation (RAG) supplies current text at answer time |
| T2 is present, but the answer omits its identifier | Request the ID in a structured response and validate it | A prompt changes the instructions for this request |
| Across many current policies the model still mishandles exceptions | Collect checked examples and compare a fine-tuned model on unseen cases | Fine-tuning changes learned weights and needs a fresh evaluation |

A **transformer** uses attention and learned layers repeatedly to update token representations. Its **context window** limits how many tokens it can consider together. Check the actual input. A long document may have pushed the qualifying words out of view. During **pretraining** the model learns broad text patterns. Later training can teach it to follow instructions. Neither step tells it that the bank changed T2 this morning.

## Inspect what comes back from the model

A draft arrives as `{"answer": "eligible", "reference": "T2"}`. The surrounding application knows the receipt is still at “notice”. Is the draft usable? First decide whether software can read the fields safely. Then ask whether the conclusion follows from the event and the rule.

Our application accepts a draft with exactly two fields. The proposed answer can be “wait”, “eligible” or a missing answer, written `null` in JSON and `None` in Python. The citation can be a string or missing. A **schema** is a contract for the shape of that data. The source of truth for the event status stays outside the model response.

```python
import json
from jsonschema import Draft202012Validator

schema = {
    "type": "object",
    "properties": {"answer": {"enum": ["wait", "eligible", None]},
                   "reference": {"type": ["string", "null"]}},
    "required": ["answer", "reference"],
    "additionalProperties": False,
}
validator = Draft202012Validator(schema)

def parse_draft(raw):
    try:
        draft = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return draft if validator.is_valid(draft) else None

for raw in ('{"answer":"eligible","reference":"T2"}', '{"answer":"wait"}',
            '{"answer":"wait","reference":"T2","status":"settled"}', 'Please wait'):
    print(raw, "→", parse_draft(raw))
```

`json.loads` turns the returned text into Python data. [The validator](https://python-jsonschema.readthedocs.io/en/stable/validate/) checks the result against the schema. Dropping `reference`, adding a new `status` field or returning prose triggers referral. The first response passes. It still contradicts T2 when the bank has only a notice.

### Compare a citation check with an evidence check

Replay six recorded drafts. The first field is the status at decision time. The second is the expected conclusion a reviewer supplied independently, often called the **gold answer**. A missing gold answer means there is insufficient evidence. Keep this answer out of the decision function. The final field is the model’s raw response.

Compare two policies on exactly these rows. The first accepts an answer if the citation is current. The second also checks that the event satisfies the rule. Predict which cases will need more human time.

```python
log = [
    ("notice",  "wait",     '{"answer":"eligible","reference":"T2"}'),
    ("settled", "eligible", '{"answer":"eligible","reference":"T2"}'),
    ("notice",  "wait",     '{"answer":"wait","reference":"T1"}'),
    ("unknown", None,       '{"answer":"wait","reference":"T2"}'),
    ("notice",  "wait",     '{"answer":"wait","reference":"T2"}'),
    ("settled", "eligible", '{"answer":null,"reference":null}'),
]

def cited(status, draft):
    return draft["answer"] if draft["reference"] == "T2" else None

def supported(status, draft):
    rule = {"notice": "wait", "settled": "eligible"}
    if status in rule and draft["answer"] == rule[status]:
        return cited(status, draft)
    return None

def audit(check, rows):
    correct = wrong = referrals = 0
    for status, gold, raw in rows:
        draft = parse_draft(raw)
        returned = check(status, draft) if draft else None
        if returned is None:
            referrals += 1
        elif returned == gold:
            correct += 1
        else:
            wrong += 1
    return correct, wrong, referrals

loose = audit(cited, log)
strict = audit(supported, log)
print("Correct, unsafe, referred", loose, strict)
assert loose == (2, 2, 2) and strict == (2, 0, 4)
```

A settled event establishes eligibility only for this fictional rule. No draft can authorise a transfer. The strict check returns two useful answers on five answerable cases. Reporting 100% correctness on returned answers alone hides three missed opportunities. A simple rules engine could return all five known conclusions directly. A better candidate for generation might be summarising free-text evidence for the reviewer.

## Test a policy change yourself

The desk adds “reversed”. A previous settlement was undone, so the reviewer must handle it. Add a second case to `extension` where the event is settled and the proposal is correct, but the source has expired. Then try a third case where a well-intentioned model invents a new field. Test your predicted referral count and cost. Each additional referral takes four minutes.

```python
extension = [
    ("reversed", None, '{"answer":"eligible","reference":"T2"}'),
    # Add your cases here.
]
expanded = log + extension
loose_new = audit(cited, expanded)
strict_new = audit(supported, expanded)
print("Citation only", loose_new, "· full evidence", strict_new)
print("Extra minutes", (strict_new[2] - loose_new[2]) * 4)
for status, gold, raw in extension:
    draft = parse_draft(raw)
    print(status, "referred at schema" if draft is None else
          "referred at evidence check" if supported(status, draft) is None else "returned")
metrics = dict(cases=len(log), answerable=sum(row[1] is not None for row in log),
               citation_only_errors=loose[1], supported_answers=strict[0],
               unsupported_answers=strict[1], human_referrals=strict[2],
               new_cases=len(extension), extra_review_minutes=(strict_new[2] - loose_new[2]) * 4)
```

<details><summary>Check where each response stops</summary>
<pre>("settled", "eligible", '{"answer":"eligible","reference":"T1"}'),
("notice", "wait", '{"answer":"wait","reference":"T2","confidence":0.99}'),</pre>
<p>The expired source passes the schema and fails the citation check. The extra field fails the schema first. Across the nine cases the looser policy gives two correct answers, three unsafe answers and four referrals. The stricter policy gives two correct, zero unsafe and seven referrals. The difference costs three times four minutes, or twelve minutes.</p>
</details>

<details><summary>Could attention give the most weight to the correct clause and still produce a wrong answer?</summary>
<p>Yes. Attention combines information. An answer can still omit the requirement to settle first. Check the proposed conclusion against both the source condition and the recorded event.</p>
</details>

## Run the same check on a local language model

The previous logs let you repeat a failure exactly. Now prepare a real model request. Keep the known status, current policy and instructions separate so you can tell which one you changed. The **system message** describes the task. The **user message** contains the question and evidence. The reviewer’s answer key never goes to the model.

Start with one question. Would switching the event from “notice” to “settled” change the model’s answer? What should happen if the event is unknown?

```python
instructions = (
    "Draft a conclusion for a human reviewer using only the supplied evidence. "
    "Answer wait if the condition is unmet, eligible if met, and null if unknown. "
    "Cite the policy ID. Return only the requested JSON object."
)

def chat_request(status, prompt):
    evidence = {"question": "Can this receipt fund the payment?",
                "status": status, "policy_id": "T2",
                "policy": "A token receipt cannot fund a payment until settlement."}
    return {"model": "gemma3:1b", "stream": False, "format": schema,
            "messages": [{"role": "system", "content": prompt},
                         {"role": "user", "content": json.dumps(evidence)}],
            "options": {"temperature": 0}}

print(chat_request("notice", instructions)["messages"])
```

The [Ollama chat API](https://docs.ollama.com/api/chat) accepts this request. `stream=False` asks for one complete response. `format` supplies the [structured output schema](https://docs.ollama.com/capabilities/structured-outputs). The temperature setting controls how much randomness enters the next token choice. Zero asks for a low-variation response. Even a well-formed, repeatable answer can contradict the evidence.

**Choose how to run it.** The default replays three fictional drafts from the log with no network calls. For live generation on your laptop, install and open [Ollama](https://ollama.com/download), then run `ollama pull gemma3:1b` in a terminal to download [this small model](https://ollama.com/library/gemma3:1b). Set `run_local = True` below. Use only this synthetic case. The [Ollama Python client](https://github.com/ollama/ollama-python) is included in the course setup. It connects to the local service, so there is no cloud key to manage. The Python package alone cannot start the model.

`client.chat(**payload)` passes the fields of the request dictionary as named arguments. Read `response.message.content` only after the service reports a complete answer. A truncated response could omit a condition.

```python
from ollama import Client, ResponseError
from httpx import HTTPError

client = Client(host="http://127.0.0.1:11434", timeout=60,
                trust_env=False, follow_redirects=False)

def ask_local(payload):
    try:
        response = client.chat(**payload)
        if not response.done or response.done_reason != "stop":
            raise ValueError("Incomplete generation")
        return response.message.content
    except (ConnectionError, ResponseError, HTTPError, ValueError) as error:
        print("Refer to reviewer · local generation failed", error)
        return None
```

**Your turn.** Run the comparison once. In live mode, add one concrete example of an unknown event to `instructions` and rerun all three statuses. Did you fix one case while breaking another? In replay mode, insert `recordings["unknown"] = '{"answer":"wait"}'` after the dictionary is created to test a missing citation. Watch where it stops. Changing the prompt alone cannot change a recording.

```python
run_local = False
recordings = {log[i][0]: log[i][2] for i in (0, 1, 3)}
print("Live local model" if run_local else "Recorded examples")
for status, recorded in recordings.items():
    raw = ask_local(chat_request(status, instructions)) if run_local else recorded
    draft = parse_draft(raw) if raw is not None else None
    answer = supported(status, draft) if draft else None
    print(status, "· draft", draft, "· reviewer sees", answer or "refer")
```

<details><summary>Check a failure before revising the prompt</summary>
<p>In replay, the notice draft incorrectly says eligible. The evidence check blocks it. A settled event can pass. An unknown event always goes to a reviewer. In live mode a connection error usually means the local app is closed. Check the model name with <code>ollama ls</code> if the server responds with 404. A failed request always requires referral here. The exercise never silently substitutes a recording for a failed live call.</p>
<p>For a fair prompt comparison, save the model version, both prompts, the exact evidence and the classifications from each run. Test new phrasings on fresh cases. These three examples can expose a problem and guide the next experiment. They cannot establish reliability.</p>
</details>

**Move on when** you can explain why duplicated evidence matters, diagnose which check stopped a draft and design a test comparing two prompts on the same evidence. Defer training a large model until you have shown what the simpler baseline cannot do.

**Decision note.** Name one task you would keep deterministic, one task you would test with generation and the measurement that would justify the difference.

**Mental model.** A model combines clues to predict text. A separate evidence check must establish whether the actual case satisfies the condition in the cited rule.
