Time series in Python • Walk-forward validation, forecast horizons and a held-out test
# Which rule would you have trusted on Friday?

Keep Oak’s Saturday log in date order and cover all but the first few weeks. We’ll compare three forecasting rules by exposing one new outcome at a time. Which would you have trusted on the Friday before each count?

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Visits | 18 | 20 | 22 | 24 | 20 | 23 | ? | ? |

We’ll choose a rule using weeks 3 through 6. Keep weeks 7 and 8 for a final check. Why start scoring at week 3? One candidate needs two earlier observations. Starting together gives each rule the same Saturdays.

## Write down three guesses for week three

We’ve seen 18 and 20. We could repeat **20**. We could extend the increase of two and predict **22**. Or we could move halfway from 18 towards 20 and predict **19**.

The last rule keeps a running estimate. After an actual count arrives, move halfway from the old estimate towards that count. The weight of one half is a choice we’ll freeze for this comparison.

## Reveal one answer and advance

Week three brings 22 visits. Repeating 20 misses by two. Continuing the rise gets it exactly right. The halfway estimate of 19 misses by three. Update that estimate to (19 + 22) ÷ 2 = 20.5 for week four.

| Saturday | Repeat | Continue change | Halfway | Actual |
|---|---:|---:|---:|---:|
| 3 | 20 | 22 | 19 | 22 |
| 4 | 22 | 24 | 20.5 | 24 |
| 5 | 24 | 26 | 22.25 | 20 |
| 6 | 20 | 16 | 21.125 | 23 |

The growth rule wins twice in a row. Then the direction changes and it misses by six and seven. Averaging the absolute misses gives 3.25 for that rule, 2.75 for repeating and about **2.66** for halfway.

Repeating the forecast, reveal and update cycle at successive dates is **walk-forward validation**. The halfway rule wins by less than a tenth of a visit on four dates. That is thin evidence. Keep the other forecasts for comparison.

## Can we make the order explicit in Python?

Use Python 3 with its standard library. Predict the first row the program will hand back. What would happen if we updated the running estimate before saving that row?

The loop stops the historical slice just before the date being predicted. Only after building the three guesses does it read the new count. The positions start at zero, so the third Saturday has position two. Each pass hands back the week number, all three guesses and the actual count for scoring. The first update happens after week two, even though scoring starts in week three.

```python
from statistics import mean

def replay(visits, weight=0.5):
    level = visits[0]
    for i in range(1, len(visits)):
        past = visits[:i]
        if len(past) >= 2:
            guesses = {
                "repeat": past[-1],
                "change": past[-1] + (past[-1] - past[-2]),
                "halfway": level,
            }
            yield i + 1, guesses, visits[i]
        level += weight * (visits[i] - level)

def errors(rows):
    scores = {}
    for rule in rows[0][1]:
        misses = [abs(actual - guesses[rule])
                  for week, guesses, actual in rows]
        scores[rule] = mean(misses)
    return scores

visits = [18, 20, 22, 24, 20, 23]
trial = list(replay(visits))
scores = errors(trial)
assert scores == {"repeat": 2.75, "change": 3.25, "halfway": 2.65625}
chosen = min(scores, key=scores.get)
```

The first `yield` hands back week 3, the three guesses 20, 22 and 19, and the observed 22. Moving the update before the guesses would give 20.5 instead of 19. That looks closer because the answer has already entered the forecast. The checks run silently when the arithmetic agrees.

## Now open the last two Saturdays

Week seven brings 30 visits and week eight brings 22. Our halfway rule predicted about 22.06 for week seven. It can use the observed 30 **after** that Saturday, giving about 26.03 for week eight.

```python
rows = list(replay(visits + [30, 22]))
assert rows[:4] == trial
test = errors(rows[4:])
assert test[chosen] == 5.984375
assert test["repeat"] == 7.5
assert test["change"] == 9.5
```

Our winner still beats the other two, yet its typical miss across these two dates is almost six visits. Winning and being accurate enough to use are different questions.

## What if we change the weight?

Follow the solid line from week six to week seven. Actual visits jump from 23 to 30. The dashed forecast can respond only in week eight, when the solid line has already fallen to 22. Move the slider to see how much the forecast follows the spike. A higher weight learns faster from the jump and can overshoot when visits drop back. Once you use these test results to pick a new weight, you’ll need fresh Saturdays to evaluate it.

Each row of the comparison contains two times. The forecast was made at the earlier cutoff. The outcome became available later. Move forward one row and that outcome can finally become an input.

## What if both weeks had to be booked at once?

At the end of week six you must commit to both weeks seven and eight. Can you still claim the second prediction was 26.03? What guess would the halfway rule actually have made?

## Check your reasoning

No. The jump to 30 had not happened yet. The halfway rule has no trend term, so both predictions at that point are 22.0625. Week eight now misses by only 0.0625. That lucky result came from a different task. Keep separate scores for one-week and two-week forecasts, matching when the office really commits.
