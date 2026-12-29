# How much liquidity should Treasury reserve?

**30 minutes · Backtest a funding decision, stress a loan and make a recommendation.**

At 16:00 the treasurer must book tomorrow’s borrowing capacity. The supplier wants a guaranteed payout. Operations proposes using a forecast to buy less capacity on quiet days. Credit proposes charging the supplier for a bridge loan. Can either proposal make the promise safe?

## 1. Translate the cash ladder into a decision

Recall the hour that sets the borrowing limit in Project 1. Retrieve the two peak draws. A colleague starting here can use the labelled worked case instead.

```python
from pilot import record, result

cash = result(1)
inputs = cash.get("metrics", {"base_draw_aed": 3_500_000, "delayed_draw_aed": 6_500_000})
base, high = inputs["base_draw_aed"], inputs["delayed_draw_aed"]
extra = high - base
assert extra > 0
print("Project 1" if cash else "Worked example", "· AED", base, high, "· difference", extra)
```

A **committed line** gives the bank the right to draw funds under agreed conditions. Unused capacity still costs money. Here, excess capacity costs one basis point per day and a shortfall costs four. A basis point is one ten-thousandth. On AED 3 million that is AED 300 versus AED 1,200. These invented charges measure only the incremental penalty for a wrong booking.

Assume temporarily that an emergency lender always fills the gap. If the chance of delay is $p$, booking low costs $1{,}200p$ on average. Booking high costs $300(1-p)$. Equate the two to find the break-even probability of 20%. Even a delay that is less likely than an on-time receipt can justify extra capacity.

## 2. Give the forecast only information available at 16:00

The first row below records a warning from the payer known before booking. The second records whether the receipt ultimately arrived late. The two lists describe the same 20 days. By the next booking, yesterday’s outcome has been confirmed.

Use the first 12 days as history. Each evening, estimate delay frequency from earlier days with the same warning. Compare that rule against **always low** and **always high** on exactly the same last eight days. The warning can be wrong.

```python
warning = [0,0,1,0,1,0,0,1,0,0,1,0, 0,1,0,1,0,1,0,0]
delayed = [0,0,1,0,0,0,0,1,0,0,1,0, 1,0,0,1,0,1,0,0]

def replay(short_bp):
    penalty = {"low": 0, "high": 0, "forecast": 0}
    misses = {policy: 0 for policy in penalty}
    for day in range(12, len(delayed)):
        past = [delayed[i] for i in range(day) if warning[i] == warning[day]]
        probability = sum(past) / len(past)
        reserve = high if probability > 1 / (1 + short_bp) else base
        required = high if delayed[day] else base
        for name, booked in (("low", base), ("high", high), ("forecast", reserve)):
            gap = required - booked
            misses[name] += int(gap > 0)
            penalty[name] += (short_bp * max(gap, 0) + max(-gap, 0)) / 10_000
        print(day + 1, f"delay estimate {probability:.0%}", "booked", reserve, "needed", required)
    return penalty, misses

cost, short_days = replay(4)
print("Total penalty in AED", cost)
print("Days short", short_days)
```

**Interpret the tie.** On the original inputs, the forecast and the high booking each cost AED 1,500. One policy needs emergency funding once. The other never does. On day 13, none of the previous comparable days were late. Zero observed delays in a small sample is weak evidence for a probability of zero.

Change the shortage charge to two basis points. Then remove the assumption that the lender is always available. What changes first, the cheapest policy or the set of feasible policies?

```python
cheaper, misses = replay(2)
print("Lower shortage price", cheaper)
print("Eligible with no emergency source", [name for name, n in misses.items() if n == 0])
```

The forecast now costs AED 900. Without emergency access it still fails the service constraint. Even the high booking requires a line of AED 6.5 million, above the original 4 million. Confirm additional capacity or narrow the promise. Eight days cannot establish future reliability.

## 3. Price a different risk

**Liquidity risk** asks whether the bank can pay on time. **Credit risk** asks what it may lose if a borrower fails to repay. A loan fee does not deliver the missing settlement cash.

Consider a separate one-year facility. Start with AED 100,000 drawn and 50,000 undrawn. Under stress the borrower draws another 25,000 before default. For each scenario multiply the chance of default (PD), the amount outstanding at default (EAD) and the fraction lost after recovery (LGD). Average the scenario losses, then discount one year at 5%. AED 1.05 next year is worth AED 1 today at that rate.

```python
# Scenario weight, PD, EAD in AED, LGD
scenarios = [(0.8, 0.02, 100_000, 0.40), (0.2, 0.08, 125_000, 0.55)]
losses = [weight * pd * ead * lgd for weight, pd, ead, lgd in scenarios]
loss_today = sum(losses) / 1.05
print("Weighted contributions", losses, "· discounted loss", round(loss_today, 2))
assert round(loss_today, 2) == 1657.14
```

The less likely stress scenario contributes AED 1,100 of the undiscounted loss, versus AED 640 from ordinary conditions. Pooling average default rates and exposures before multiplying hides their dependence. A proposed fee must also cover funding, operations, capital and uncertainty. This teaching calculation cannot set a lending price or an accounting allowance.

## 4. Make a decision a colleague can challenge

Open `portfolio/decision-brief.md` after running the last cell. Bring one result and one failure from each project you ran. Use this structure when deciding whether to build, test or monitor an idea.

| Opportunity | Evidence to collect next | Owner and stopping rule |
|---|---|---|
| Better alert selection | Replay both queues in parallel over several cycles, auditing a sample outside both lists | Operations pauses if any feature arrives too late or capacity is exceeded |
| Agent-assisted evidence | Time matched reviews including source checks and referrals | Engineering stops on an unsupported assertion or an unauthorised lookup |
| Quantum scheduling | Request reproducible workloads and full timings, then compare with the best feasible incumbent | Research revisits only when deadlines, validity and total cost are measured together |

**Write your recommendation.** Give Treasury a limit, explain the assumption that fails under stress and choose one experiment worth the next month. State who owns it, what to measure and the result that would make you stop. Revisit the claim after a week using a different shortage cost.

```python
record(5, dict(forecast_penalty_aed=cost["forecast"], high_penalty_aed=cost["high"],
               forecast_short_days=short_days["forecast"],
               discounted_credit_loss_aed=round(loss_today, 2)), note="")
```

**Only if needed** · [Rolling forecasts and liquidity stress](library/projects/02-liquidity-forecasting.ipynb) · [Bonds, yield curves and swaps](library/studies/04-hedge-pricing/31-bonds-curves-and-swaps.ipynb) · [Hedge pricing and quantum estimation](library/projects/04-hedge-pricing.ipynb) · [Full investment review](library/projects/08-investment-committee.ipynb)
