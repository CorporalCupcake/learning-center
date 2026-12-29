# How much borrowing capacity should Treasury reserve?

At 16:00 on Friday the desk must reserve tomorrow’s borrowing capacity. Booking more gives Treasury room to handle a delay. Reserving unused capacity costs money. A colleague proposes predicting the average draw and reserving exactly that amount. Which contractual terms would you need before judging that idea?

Use the Saturday ladder without the optional cash buffer. Each replay day has the same scheduled payouts and one uncertain receipt. The peak is AED 3.5 million when C01 settles at 11:00 and AED 6.5 million when it settles at 17:00. The bank currently has a four-million line. First compare proposed bookings assuming the lender will resize the line. Then check whether the chosen policy is deliverable.

```python
from pilot import result

saved = result(1).get("metrics", {})
low = saved.get("base_draw_aed", 3_500_000)
high = saved.get("delayed_draw_aed", 6_500_000)
line = saved.get("committed_line_aed", 4_000_000)
print("Saved ladder" if saved else "Worked example", low, high, line)
assert high > low
```

## Turn an error into a funding cost

Suppose emergency borrowing is always available for now. Each dirham of excess capacity costs one basis point per day. Each dirham of missing capacity costs four basis points in extra emergency charges. One basis point is one ten-thousandth. These invented penalties capture the incremental cost of a booking error. Interest on the amount actually drawn is common to both strategies and excluded.

The two possible peaks differ by three million. If the desk books low and the receipt arrives late, it incurs AED 1,200. If it books high and the receipt arrives on time, it incurs AED 300. At a delay probability of 25%, which mistake would you risk? Compare the expected penalty for each endpoint with booking the mean.

```python
def penalty(booked, needed, short_bp):
    gap = needed - booked
    return (short_bp * max(gap, 0) + max(-gap, 0)) / 10_000

p = 0.25
for booked in (low, low + p * (high - low), high):
    average = (1 - p) * penalty(booked, low, 4) + p * penalty(booked, high, 4)
    print("Booked", booked, "Expected penalty in AED", average)
```

Booking high costs AED 225 on average, compared with AED 300 for low and AED 281.25 for the mean. For each additional dirham booked between the peaks, the expected saving in basis points is four times the delay probability minus the probability of timely settlement. That saving crosses zero at 20%. The slope is constant between peaks, so an endpoint minimises expected cost. At a tie we choose high for its margin of safety.

With a continuous distribution this logic targets the 80th percentile. A forecast trained to minimise squared error targets the conditional mean. The funding contract determines which target matters.

## Replay each booking as it happened

The payer sometimes sends a warning before the cutoff. A one in the first list means the warning was available at booking. A one in the second means the receipt ultimately arrived late. Assume each outcome is verified by the next booking. These twenty invented days are ordered from earliest to latest.

```python
warning = [0,0,1,0,1,0,0,1,0,0,1,0, 0,1,0,1,0,1,0,0]
delayed = [0,0,1,0,0,0,0,1,0,0,1,0, 1,0,0,1,0,1,0,0]

def estimate(day, lag=1):
    past = [delayed[i] for i in range(max(0, day - lag + 1))
            if warning[i] == warning[day]]
    return sum(past) / len(past) if past else 1.0

print("Day 13 estimate", estimate(12))
```

The first twelve days form the initial training sample. Each subsequent day becomes a new forecast origin. Refit using all available earlier outcomes with the same warning state. With no comparable history, reserve high as a precaution. Test fixed low and high bookings alongside this rule on the same dates.

```python
def replay(short_bp, lag=1):
    threshold = 1 / (1 + short_bp)
    rows = {name: [] for name in ("low", "high", "forecast")}
    for day in range(12, len(delayed)):
        probability = estimate(day, lag)
        reserve = high if probability >= threshold else low
        needed = high if delayed[day] else low
        for name, booked in (("low", low), ("high", high), ("forecast", reserve)):
            rows[name].append((booked, needed))
        print(day + 1, f"{probability:.0%}", reserve, needed)
    return rows

def report(rows, short_bp):
    totals = {}
    for name, pairs in rows.items():
        cost = sum(penalty(b, n, short_bp) for b, n in pairs)
        misses = sum(n > b for b, n in pairs)
        worst = max(max(n - b, 0) for b, n in pairs)
        totals[name] = (cost, misses, worst)
        print(name, "AED", cost, "days short", misses, "largest gap", worst)
    return totals

bookings = replay(4)
scores = report(bookings, 4)
```

The forecast and the high booking each cost AED 1,500. Day 13 explains why that tie matters. None of eight earlier days without warnings had a delay. The next one does. The forecast needs three million in emergency cash. Booking high never needs emergency funding in this sample. Eight test days offer little evidence about a future service guarantee.

## Remove the backup lender

A lower emergency charge sounds attractive. Predict the new threshold at two basis points. Then suppose the lender can only cover AED 1.5 million of each shortfall. Test which strategies can honour both possible receipt times, including a delay on a day without a warning. Then change the backup to AED 3 million. Does that make the forecast deliverable within today’s committed limit?

```python
rate, backup = 2, 1_500_000
trial = replay(rate)
trial_scores = report(trial, rate)
for name, pairs in trial.items():
    required_line = max(b for b, n in pairs)
    robust = all(b + backup >= high for b, n in pairs)
    print(name, "covers either outcome", robust, "extra line", max(0, required_line - line))
```

<details><summary>Check the revised contract</summary>

The threshold rises to one third. The forecast costs AED 900 under unlimited emergency access. With the cap, a low booking can only reach AED 5 million. Of these three rules only booking high covers either outcome at every tested origin. It still requires an additional AED 2.5 million of committed capacity. A fourth option could reserve AED 5 million if the entire backup were contractually reliable. With three million of backup even the low booking covers the delay. The forecast still requests AED 6.5 million on warning days, above the existing four-million limit.

</details>

```python
metrics = dict(forecast_penalty_aed=scores["forecast"][0],
               high_penalty_aed=scores["high"][0], forecast_short_days=scores["forecast"][1],
               worst_shortfall_aed=scores["forecast"][2], extra_line_aed=max(0, high - line))
```

**Move on when** you can derive the booking threshold, replay a day without future labels and reject an unaffordable or unavailable strategy. Defer seasonal models until you have longer histories.

**Decision note.** Choose a booking rule for the capped contract. State the capacity Treasury must secure and one timestamp you would verify before trusting the warning.
