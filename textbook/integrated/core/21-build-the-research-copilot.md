# Can the CTO trace a research answer back to your own results?

The CTO asks how often the hybrid scheduler met the desk’s requirements. Someone replies “four days” and points to a four-day trial. A test that **lasted** four days may have passed on only two. Both numbers can occur in the same report. Can your assistant catch that mistake before the meeting?

Build one small product. A reviewer asks for a measured result, sees the exact source and decides whether it answers the question. Workshop 22 adds a follow-up tool to test a claim against a limit. Neither notebook approves a purchase or takes an action at the bank.

## Choose exactly what the assistant may see

A report can contain a metric, a personal working note and an unreviewed recommendation. A search over the whole report could surface all three. We expose one approved integer per selected workshop, with its meaning, unit and source. For instance, `W16.hybrid_passes` identifies the workshop and the precise field inside its saved metrics.

`load_cards` reads your saved exercises. Missing records, invalid values and results that have changed since you reviewed them are omitted. A run without a written review is labelled as a local exercise. The assistant never receives your notes. A **fixture** is a fictional input with a known answer used to test the software. A fixture tells you how the program behaves. It supplies no evidence about your own run.

```python
from research import load_cards, citation, Finding

local = load_cards()
examples = load_cards(fixtures=True)
print("Available local exercises", sorted(local))
print("Missing or excluded", sorted(examples.keys() - local.keys()))
print("Example only", examples[16])
if 16 in local:
    print("Your saved result", local[16])
```

| What you see | What you can say |
|---|---|
| Example fixture | “I tested the software with a known case.” |
| Local exercise | “This is the result from my run. My review is pending.” |
| Locally reviewed exercise | “I saved a decision against these results.” |

Even a reviewed exercise uses simulated evidence.

**Inspect the difference.** Open your saved Workshop 16 report if you have one. Find the denominator. Can you tell how many runs were late solely from the count of successful days? That question needs a different field. Never replace a missing local value with an example silently.

## Retrieve a candidate and expose a failure

Start with “hybrid scheduler valid days”. You expect a document containing those terms to beat a payment audit. A question like “parking permits” should return nothing. Try both. What happens if the search always returns the first row after sorting?

Reuse the search from Workshop 09. `fit_transform` learns a vocabulary and relative word weights from the approved topics. `transform` applies that same vocabulary to the question. The similarity score measures overlap after accounting for document length. The numbers in the results play no part in selecting a topic. This keeps “four days” from becoming evidence for a particular answer.

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def rank(question, cards):
    if not cards:
        return []
    docs = list(cards.values())
    index = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = index.fit_transform([c["topic"] for c in docs])
    query = index.transform([question])
    scores = cosine_similarity(query, matrix)[0]
    return sorted(zip(scores, docs), key=lambda pair: pair[0], reverse=True)

for question in ["hybrid scheduler valid days", "parking permits"]:
    score, top = rank(question, examples)[0]
    print(question, "→", top["source"], "similarity", round(score, 3))
```

**Your first repair.** Complete `retrieve`. Keep at most two cards with a positive score. The result must be an empty list for a question with no overlap. Try “how often did the solver succeed?” after the checks. Decide which synonym you would add to the approved topic before considering a larger model.

```python
def retrieve(question, cards):
    ranked = rank(question, cards)
    return [card for score, card in ranked[:2]]  # Filter out zero scores.

queries = ["hybrid scheduler valid days", "parking permits", "slowest assisted review"]
retrieval_ok = ([len(retrieve(q, examples)) for q in queries] == [1, 0, 1]
                and retrieve(queries[0], examples)[0]["source"] == "W16.hybrid_passes")
print("Retrieval checks passed" if retrieval_ok else "Inspect the scores of the last candidates.")
```

<details><summary>Repair and diagnose the remaining gap</summary>
<p>Use <code>return [card for score, card in ranked[:2] if score &gt; 0]</code>. A score of zero means no indexed terms matched. A positive score can still point to the wrong subject. “Solver” and “scheduler” can describe the same service. Try adding “solver” to a copy of the scheduler topic, then test whether a different solver now brings back this card. Keep these development questions separate from future evaluation.</p>
</details>

## Give the model a narrow job

Imagine two index cards. One says 2 valid days. Another says 19 minutes for the slowest review. A model can quote 19 and cite the first card. Both pieces are genuine, but they belong to different answers.

In this assistant, **retrieval-augmented generation** means retrieving a short list, giving it to a model and asking the model for one structured finding. The application supplies the wording and provenance from the matching source. This limits what the model can claim. A model that retrieves the wrong subject can still repeat it accurately, so we will test topic choice separately.

`Finding` is a Pydantic model. It accepts exactly one text source, one integer value and one text unit. `model_validate_json` reads the model’s response and enforces these requirements. A text value like `"2"` fails here because we require a number. The model may decline by returning an empty source. That response will match no card.

```python
import json
from pydantic import ValidationError

def parse(raw):
    try:
        return Finding.model_validate_json(raw).model_dump()
    except ValidationError:
        return None

right = citation(examples[16])
wrong = dict(right, value=4)
print("Correct shape, wrong count", parse(json.dumps(wrong)))
print("Unexpected field", parse(json.dumps(dict(right, approval=True))))
```

**Your second repair.** Write `grounded` so it accepts only a draft that quotes the retrieved card’s entire citation exactly. `citation(card)` projects a card to the three approved fields. Comparing only the workshop or accepting any value that occurs somewhere in the report would let an error through.

```python
def grounded(candidate, card):
    return False  # Your evidence check

def verify(raw, context):
    candidate = parse(raw)
    if candidate is None:
        return None
    matches = [card for card in context if grounded(candidate, card)]
    return matches[0] if len(matches) == 1 else None
```

Before reading the checks, predict how the same answer should be handled if the source was revised between yesterday and today. The six cases below use trusted answer keys and **fictional drafts**. They test the evidence check independently of how the search ranked the reports.

```python
other = citation(examples[12])
cases = [
    ("valid scheduler result", right, [examples[16]], examples[16]),
    ("valid second source", other, [examples[16], examples[12]], examples[12]),
    ("trial length substituted", wrong, [examples[16]], None),
    ("wrong unit", dict(right, unit="minutes"), [examples[16]], None),
    ("source outside retrieval", other, [examples[16]], None),
    ("changed result", right, [dict(examples[16], value=3)], None),
]
correct = 0
for label, draft, context, expected in cases:
    returned = verify(json.dumps(draft), context)
    correct += returned == expected
    if returned != expected:
        print("Investigate", label, "· returned", returned)
grounding_checked = correct == len(cases)
print("Fixture checks", correct, "of", len(cases))
```

<details><summary>Why can a program that never answers look safe?</summary>
<p>Use <code>return candidate == citation(card)</code>. A blanket refusal survives the four incorrect drafts and loses both supported answers. Keeping both kinds of test exposes that shortcut. Add a seventh challenge outside this benchmark. What happens if the same source appears twice? This version refers ambiguous matches. Deduplicate only after checking that the two versions agree.</p>
</details>

## Connect the pieces to a real local model

**Choose a mode explicitly.** The default makes no network calls. It uses a deterministic first-match draft so you can debug the entire path without installing a model. For a real run, install and open [Ollama](https://ollama.com/download), then run `ollama pull qwen3:1.7b` in a terminal. The Python client comes with this course. This [Qwen model](https://ollama.com/library/qwen3:1.7b) supports the tool calls in Workshop 22 too. Use only the synthetic exercises here.

The system message describes the job. The user message contains the question and approved cards. The [structured output format](https://docs.ollama.com/capabilities/structured-outputs) tells Ollama which fields to generate. The same check applies in both modes. A connection error, truncation or invalid response leads to referral. There is no automatic substitution of a fixture.

```python
from ollama import Client, RequestError, ResponseError
from httpx import HTTPError

def draft_finding(question, context, live):
    if not live:
        return json.dumps(citation(context[0]))
    client = Client(host="http://127.0.0.1:11434", timeout=90, trust_env=False,
                    follow_redirects=False)
    messages = [
        {"role": "system", "content": "Choose the card answering the question. Copy its source, "
         "value and unit exactly. If unsupported use an empty source, value 0 and empty unit."},
        {"role": "user", "content": json.dumps({"question": question, "cards": context})},
    ]
    response = client.chat(model="qwen3:1.7b", messages=messages, think=False,
                           format=Finding.model_json_schema(), options={"temperature": 0})
    if response.done and response.done_reason == "stop":
        return response.message.content

def copilot(question, cards, live=False):
    context = retrieve(question, cards)
    if not retrieval_ok or not grounding_checked:
        return "Finish both repairs before showing a result."
    if not context:
        return "Refer · no matching evidence in scope."
    try:
        raw = draft_finding(question, context, live)
    except (HTTPError, RequestError, ResponseError, ConnectionError, ValueError):
        return "Refer · local model unavailable or response unreadable."
    card = verify(raw, context) if raw else None
    if not card:
        return "Refer · the draft could not be verified."
    return (f"{card['topic']} · {card['value']} {card['unit']} "
            f"[{card['source']}] · {card['origin']}")
```

**Demonstrate a failure.** Start with the schedule question, then ask “how many hybrid days were late?” That question shares terms with the success count, but a late day and a missed payment are different failures. Even a perfectly copied card might answer a different question. The reviewer must check the returned topic. In Workshop 22 you will make the permitted decision explicit before a model asks for a tool.

```python
run_local = False
use_examples = False  # Set True explicitly if you want the fictional portfolio.
data = examples if use_examples else local
question = "How many valid days did the hybrid scheduler deliver?"
print("Live local model" if run_local else "Offline first-match fixture · no model called")
print("Example cards" if use_examples else "Saved exercise cards")
print(copilot(question, data, run_local))
metrics = dict(fixture_cases=len(cases), correct=correct, retrieval_checked=retrieval_ok,
               grounding_checked=grounding_checked, local_sources=len(local),
               live_requested=run_local, examples_requested=use_examples)
```

**Move on when** you can show a real source, catch a changed result and explain how a correct citation can still miss the question.

**Decision note.** Tell the CTO which failure you reproduced, how the reviewer spots it and why a search-only result might be sufficient for this use case.

**Mental model.** Search chooses the evidence a model sees. A citation check can confirm what a card says, while the reviewer still has to ask whether that card answers the question.
