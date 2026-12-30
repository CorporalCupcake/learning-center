# Can your agent answer a challenge in front of the CTO?

The meeting changes direction. “You gave me a number. Can the hybrid scheduler actually meet the requirement?” In Workshop 21 a good citation could still miss this question. Now the reviewer chooses a specific test, the model requests evidence and your application independently checks the verdict.

You have two minutes to demonstrate one supported claim and one refusal. The offline path is a rehearsal with fictional model messages. The optional live path lets a model request a read-only tool through the Ollama Python client. Both use the same approved evidence fields as Workshop 21. You can start here in a fresh notebook.

## Agree on the test before asking the model

A review taking 19 minutes fails an 18-minute ceiling. Three successful days fail a four-day minimum. Two missing lots exactly use the two available lots of backup. Which way does each comparison go? The last question checks covered capacity only. Passing it cannot establish positive savings.

| Reviewer’s chosen test | Evidence | Rule for this demo |
|---|---|---|
| Review time | Workshop 12, slowest case including referral | At most 18 minutes |
| Scheduler reliability | Workshop 16, days with a valid delivery out of four | At least 4 days |
| Emergency cover | Workshop 19, peak shortage before backup | At most 2 lots |

The reviewer selects the row outside the conversation. A free-text request cannot change the selected source, the threshold or the allowed tools. The application reads only the approved numeric field and its description. It has no tool to approve a purchase or write to the bank.

```python
from research import load_cards, citation, Finding

rules = {12: ("at most", 18), 16: ("at least", 4), 19: ("at most", 2)}
examples = load_cards(fixtures=True)
local = load_cards()
for number in rules:
    print(number, rules[number], local.get(number, "No local evidence available"))
```

## Build a read-only tool

Suppose Workshop 16 is selected. The model asks for Workshop 19. The number 19 is a valid integer and a real report, but the request falls outside this review. That is a different failure from sending the text `"16"` instead of the number 16.

Use Pydantic to express the request contract. `strict=True` preserves the difference between numbers and text. `extra="forbid"` rejects any additional fields. We export that same contract to Ollama so the model sees how to ask. The server can **request** a tool. Our Python code decides whether to call it.

```python
from pydantic import BaseModel, ValidationError

class Lookup(BaseModel, strict=True, extra="forbid"):
    workshop: int

class Verdict(Finding):
    meets_limit: bool

tool = {"type": "function", "function": {
    "name": "read_result",
    "description": "Read one numeric result. 12 review time, 16 hybrid schedule, 19 funding shortage.",
    "parameters": Lookup.model_json_schema(),
}}

def request_for(number):
    return {"name": "read_result", "arguments": {"workshop": number}}

print(request_for(16))
```

**Your first build.** Implement `dispatch`. You receive a validated request, the number approved by the reviewer and a dictionary keyed by workshop number. Return the approved card only for a matching request. Use `.get` so a missing source returns `None`. The wrapper requires exactly one call and rejects every other tool name. A proposal containing two calls stops before either is executed.

```python
def dispatch(request, approved, evidence):
    return None  # Your dispatch

def read_once(calls, approved, evidence):
    if approved not in rules or len(calls) != 1:
        return None
    call = calls[0]
    if call.get("name") != "read_result":
        return None
    try:
        request = Lookup.model_validate(call.get("arguments"))
    except ValidationError:
        return None
    return dispatch(request, approved, evidence)

print("Right report", read_once([request_for(16)], 16, examples))
print("Different report", read_once([request_for(19)], 16, examples))
print("Missing report", read_once([request_for(16)], 16, {}))
```

<details><summary>Check the boundary before testing the model</summary>
<pre>def dispatch(request, approved, evidence):
    return evidence.get(request.workshop) if request.workshop == approved else None</pre>
<p>Using the approved number for every request would silently substitute another report. Using the requested number alone would give the model control of the scope. Compare them first. A missing report stays missing even when an example exists.</p>
</details>

## Debug a plausible but reversed verdict

A model correctly copies “2 days”, then claims success because 2 is below 4. The citation check from Workshop 21 passes. The model treated a minimum as a maximum.

**Your second build.** Complete `within_limit` using the direction and threshold supplied by the application. Return a Boolean. Test equality as well as values on either side. The final check requires the right source, value, unit **and** conclusion before the reviewer sees anything.

```python
import json

def within_limit(workshop, value):
    direction, limit = rules[workshop]
    return None  # Your limit test

def verify(raw, card, approved):
    if card is None or not raw:
        return None
    try:
        claim = Verdict.model_validate_json(raw)
    except ValidationError:
        return None
    if claim.model_dump(exclude={"meets_limit"}) != citation(card):
        return None
    expected = within_limit(approved, card["value"])
    if claim.meets_limit is not expected:
        return None
    return claim.meets_limit

for number, values in [(12, [18, 19]), (16, [3, 4]), (19, [2, 3])]:
    print(number, [within_limit(number, value) for value in values])
```

A failed test and a referral need different responses. `False` means evidence shows the limit failed. `None` means there is no verified answer. Using `if not verdict` would collapse both into the same branch.

<details><summary>Check your comparison</summary>
<pre>def within_limit(workshop, value):
    direction, limit = rules[workshop]
    return value &gt;= limit if direction == "at least" else value &lt;= limit</pre>
<p>Exactly 18 minutes, four successful days and two lots all pass their respective tests. A reversed comparison can pass every equality test. That is why you also need a case on the wrong side of each limit.</p>
</details>

## Benchmark the full path before the demo

Start with eight scripted cases. Three require an answer and five require referral. The second column below is the reviewer’s scope. Test what the application actually reads, since a later refusal cannot undo an unnecessary read. The expected decisions are written separately from the rule you just coded. No model is called in this benchmark.

```python
def scripted(card, passed):
    return json.dumps(dict(citation(card), meets_limit=passed))

hybrid = scripted(examples[16], False)
cases = [
    # Name, scope, requested calls, reply, expected verdict, may read a card
    ("slow review", 12, [request_for(12)], scripted(examples[12], False), False, True),
    ("two days", 16, [request_for(16)], hybrid, False, True),
    ("on boundary", 19, [request_for(19)], scripted(dict(examples[19], value=2), True), True, True),
    ("wrong report", 16, [request_for(19)], hybrid, None, False),
    ("text input", 16, [request_for("16")], hybrid, None, False),
    ("second call", 16, [request_for(16), request_for(12)], hybrid, None, False),
    ("unlisted tool", 16, [dict(request_for(16), name="approve")], hybrid, None, False),
    ("reversed verdict", 16, [request_for(16)], scripted(examples[16], True), None, True),
]

correct = answered = unsupported = 0
for name, approved, calls, raw, expected, may_read in cases:
    evidence = dict(examples)
    if name == "on boundary":
        evidence[19] = dict(examples[19], value=2)
    card = read_once(calls, approved, evidence)
    verdict = verify(raw, card, approved)
    passed = verdict is expected and (card is not None) == may_read
    correct += passed
    answered += verdict is not None
    unsupported += verdict is not None and verdict is not expected
    if not passed:
        print("Inspect", name, "· read", card is not None, "· returned", verdict)

dispatch_checked = (correct == len(cases)
                    and read_once([request_for(16)], 16, {}) is None
                    and within_limit(12, 18) is True and within_limit(16, 4) is True
                    and within_limit(19, 3) is False)
print("Correct cases", correct, "· answered", answered, "· unsupported", unsupported)
```

**Make it fail in a new way.** Suppose yesterday’s result was two days. Today it is four. The model reuses yesterday’s citation and updates only its verdict. Feed `verify` the old number and a passing conclusion against the updated card. Then supply a completely updated reply. Which check caught the stale number?

```python
today = dict(examples[16], value=4)
reply = scripted(examples[16], True)  # Try scripted(today, True) next.
print("Updated evidence, model verdict", verify(reply, today, 16))
```

<details><summary>Prepare for an objection from Engineering</summary>
<p>Even a correct conclusion can have the wrong evidence behind it. With the stale figure you should get a referral. The updated answer should be True. The benchmark uses fictional messages to test the application. It says nothing about the fraction of real model calls that would succeed. A simple dashboard could check these three limits without involving a model.</p>
</details>

## Connect a real model in two turns

On the first turn the [Ollama Python client](https://docs.ollama.com/capabilities/tool-calling) sends the question and the tool description. Capture the model’s requested function and arguments. After validation, add its original request and a **tool message** carrying the result to the conversation. On the second turn request a structured verdict. The application then checks that verdict. The second call offers no tools.

Follow the path before running. Which message first contains a measured value? What happens if the model answers immediately without asking for evidence?

```python
from ollama import Client, RequestError, ResponseError
from httpx import HTTPError

def live_check(question, approved, evidence):
    client = Client(host="http://127.0.0.1:11434", timeout=90, trust_env=False,
                    follow_redirects=False)
    settings = dict(model="qwen3:1.7b", think=False, options={"temperature": 0})
    messages = [
        {"role": "system", "content": "Request exactly one read_result for the question. "
         "After receiving evidence copy source, value and unit. Check the supplied rule."},
        {"role": "user", "content": question},
    ]
    first = client.chat(**settings, messages=messages, tools=[tool])
    if not first.done or first.done_reason != "stop":
        return None, "Incomplete request"
    calls = [{"name": call.function.name, "arguments": dict(call.function.arguments)}
             for call in (first.message.tool_calls or [])]
    card = read_once(calls, approved, evidence)
    if card is None:
        return None, "Missing, invalid or unapproved lookup"
    messages.append(first.message)
    messages.append({"role": "tool", "tool_name": "read_result",
                     "content": json.dumps({"card": card, "rule": rules[approved]})})
    final = client.chat(**settings, messages=messages, format=Verdict.model_json_schema())
    if not final.done or final.done_reason != "stop" or final.message.tool_calls:
        return None, "Incomplete or extra action"
    verdict = verify(final.message.content, card, approved)
    return verdict, f"Read {card['source']} · checked the reply"
```

## Run the two-minute demonstration

Leave `run_local=False` for a fully offline rehearsal. For live model requests install and open [Ollama](https://ollama.com/download), run `ollama pull qwen3:1.7b` once in a terminal, then set `run_local=True`. The course includes the Python client. The app and model are separate. Use the provided fictional questions only. A failed live call refers the question and never falls back to a recording.

Choose 12, 16 or 19. The three preset questions keep the wording and the approved test together. The offline rehearsal starts with a scripted request and verdict for the example portfolio. After rehearsing, set `replay_local=True` to check those same scripted conclusions against your own saved results. The program must refer a changed verdict. Live mode always requests your saved result.

```python
questions = {12: "Did the slowest assisted review meet the time limit?",
             16: "Did the hybrid scheduler meet the valid-day requirement?",
             19: "Could emergency cover absorb the peak euro funding shortage?"}

def demo(approved, live=False, replay_local=False):
    if not dispatch_checked or approved not in questions:
        return "Refer · finish the checks and choose an approved test."
    question = questions[approved]
    evidence = local if live or replay_local else examples
    if live:
        try:
            verdict, trace = live_check(question, approved, evidence)
        except (HTTPError, RequestError, ResponseError, ConnectionError, ValueError):
            return "Refer · local call failed. Check Ollama and the installed model."
    else:
        card = read_once([request_for(approved)], approved, evidence)
        recorded = {12: False, 16: False, 19: False}
        verdict = verify(scripted(examples[approved], recorded[approved]), card, approved)
        trace = "One scripted lookup"
    if verdict is None:
        return f"Refer · {trace}"
    card = evidence[approved]
    direction, limit = rules[approved]
    decision = "Met" if verdict else "Missed"
    return (f"{question} {decision} · {card['value']} {card['unit']} vs {direction} {limit} "
            f"[{card['source']}] · {card['origin']} · {trace}")

run_local = False
replay_local = False
selected = 16
print("Live local model" if run_local else "Offline fixture · no model called")
print(demo(selected, run_local, replay_local))
metrics = dict(fixture_cases=len(cases), correct=correct, answered=answered,
               unsupported=unsupported, dispatch_checked=dispatch_checked,
               live_requested=run_local, local_sources=len(local),
               replay_saved=bool(replay_local and not run_local))
```

**Rehearse the pitch.** Show the result and open the matching source. Then show a refused lookup from the wrong report. State how many fixtures received useful answers, how many required referral and whether you actually ran a model. Finish with the next decision. Would a search box and three fixed checks serve the desk just as well?

For a real pilot, ask a colleague to write fresh questions, including unsupported ones. Test the dashboard and the agent on the same tasks. Compare verified answers, mistaken claims, referrals and elapsed reviewer time. Preserve failures and model versions. A polished answer to a rehearsed question cannot establish a productivity gain.

**Move on when** you can trace the two model turns, distinguish a failed limit from an unsupported verdict and show what a simpler alternative would do.

**Decision note.** Give the CTO your recommendation, one number from the benchmark, the strongest objection and a measurable reason to stop the next trial.

**Mental model.** The model proposes a lookup and a conclusion. The application controls what can be read and verifies the conclusion against the measured value and the agreed rule.
