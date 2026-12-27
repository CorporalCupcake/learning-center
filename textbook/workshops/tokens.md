Build a tiny language model and evaluate it
# Can four sentences teach a computer to finish a fifth?

Start with four tiny training sentences. Three say “pets allowed” and one says “pets prohibited”. Lowercase the text and split at spaces so each word is a token. When the program sees “pets”, what evidence does it have for the next token?

## Turn counts into predictions

Three of four endings are “allowed”, so use 3/4 for its probability. What probability does that leave for “welcome”, which never appeared? What should the denominator become if we credit each of three possible endings with one extra occurrence?

Run the example with Python 3 and the standard library. Each line splits into two words. Position `[1]` supplies the second word to `Counter`, which tallies its occurrences. The two checks pass silently if both predictions match.

```python
from collections import Counter

pairs = ["pets allowed"] * 3 + ["pets prohibited"]
counts = Counter(line.split()[1] for line in pairs)
vocabulary = ["allowed", "prohibited", "welcome"]

def probability(word, extra):
    total = sum(counts.values()) + extra * len(vocabulary)
    return (counts[word] + extra) / total

assert probability("allowed", 0) == 0.75
assert probability("welcome", 1) == 1 / 7
```

A model that predicts a word from just the previous one is a **bigram model**. Here we fitted only the row for “pets”. The word “welcome” has no count. Without adjustment it gets probability zero, so its negative log score on a future sentence is infinite.

## Why add one?

Pretend each possible ending occurred once more. Counts become 4, 2 and 1 out of 7. This is **add-one smoothing**. One is a choice. Larger additions push all probabilities closer to equal. Choose the strength on separate text.

A longer context could distinguish “service pets” from “all pets”. It also creates more combinations whose exact counts may be zero. Learned representations let a model share information across contexts.

Three out of four is a fact about this training text. For Oak’s actual lease we need the rule that applies at Oak. A good guess about the next word can still give a buyer the wrong answer.

## Which predictor wins?

The next two endings are “allowed” and “welcome”. Compare the probability each model assigns to the pair, assuming independent examples. Would the winner know Oak’s pet policy?

## Check your reasoning

The raw model gives the pair probability zero. The smoothed model gives 4/7 × 1/7 = 4/49. It handles this sample better. Neither has been shown Oak’s lease. Retrieve and verify the applicable clause before answering.
