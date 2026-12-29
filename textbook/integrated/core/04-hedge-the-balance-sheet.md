# Can a hedge protect equity without breaking the cash plan?

The bank has a five-year fixed-rate bond and one-year funding. Treasury proposes a swap to reduce losses if rates rise. The swap dealer requires cash collateral if the swap loses value. A call for collateral could arrive just before the Saturday payout. Choose a hedge size and a borrowing commitment together.

**Predict the trade-off.** When rates fall, which position gains value? Which position might require cash before the bank can realise that gain?

## Look at two clocks

Imagine lending for five years but agreeing the price of your own borrowing for only one year. Your borrower can keep paying exactly what was promised while your lender asks for more next year. The mismatch comes from **when each side can change its rate**. A bond here is a promise to pay interest each year and return the original amount, the principal, at the end. Each periodic interest payment is a coupon.

Asset and liability management (ALM) studies how the timing and pricing of a bank’s assets and funding interact. Isolate one slice of the bank in AED, ignoring credit losses and transaction costs.

| Position | Contract |
|---|---|
| Bond asset | AED 10 million principal, annual 5% coupon, principal returned at year five |
| Term funding liability | Borrow AED 8 million at 5%, repay AED 8.4 million at year one |
| Equity funding | Remaining AED 2 million, no contractual interest |

The first year earns AED 500,000 of coupon income and costs AED 400,000 of interest. The bank still has to find eight million to repay principal. Suppose it can refinance the same amount for another year at 7%. Next year’s interest expense rises to AED 560,000. Annual net interest income turns negative while the bond continues paying exactly as promised.

The second clock is **economic value today**. Imagine selling the bond immediately after market rates rise. A buyer could earn more elsewhere, so the price must fall. Discount each promised payment at the new market rate. A payment due in year five is divided by five years of compounded growth. Assume one flat annual rate across maturities and value the book just before the first accrual period.

Work backwards through one coupon. At 7%, AED 500,000 due in a year is worth 500,000 ÷ 1.07 ≈ 467,290 today. For a coupon due in two years divide again to get about 436,719. In the code `t` counts how many years to step back. `(1 + rate)**t` multiplies the one-year growth factor by itself that many times. Apply this to each coupon, add the discounted principal once, then subtract the value of the bank’s debt to see what remains for the owners.

```python
face, borrowed = 10_000_000, 8_000_000
coupon = 0.05

def bond(rate):
    coupons = sum(face * coupon / (1 + rate)**t for t in range(1, 6))
    return coupons + face / (1 + rate)**5

def liability(rate):
    return borrowed * (1 + coupon) / (1 + rate)

def equity_value(rate):
    return bond(rate) - liability(rate)

for rate in (0.05, 0.07, 0.03):
    print(f"{rate:.0%}", "bond", round(bond(rate)), "debt", round(liability(rate)),
          "economic equity", round(equity_value(rate)))
assert abs(equity_value(0.05) - 2_000_000) < 0.01
```

At 7% both present values fall. The longer asset loses about AED 820,039 while the shorter obligation becomes about AED 149,533 cheaper in present value. The net drop of AED 670,507 occurs in the valuation immediately. The contractual repayment remains AED 8.4 million. Selling the bond, recognising an accounting loss and paying the lender are separate events.

## Change the rate exposure

What could offset a rise in the bank’s funding cost? Imagine a second agreement on AED 6 million. At a 7% reset you receive 420,000 and owe 300,000, leaving +120,000 for a full year. At 3% you receive 180,000 and owe the same 300,000, leaving −120,000. You exchanged two interest calculations. No one lent the bank another six million.

In a **pay-fixed swap** the bank pays 5% and receives a floating rate on an agreed notional amount for five years. The notional sets the interest amounts and never changes hands. At a floating reset of 7%, a six-million swap earns a net AED 120,000 over a full year at that rate. This can offset the increase in refinancing cost.

For today’s valuation, imagine a floating-rate bond received and a fixed-rate bond delivered. Equal principal exchanges cancel. At a reset the floating bond is worth its principal under our single-curve assumptions. The fixed bond has the same terms as our asset. Hence the swap value is the notional times one minus the fixed bond price per dirham of face value.

Suppose the fixed bond trades at 1.09 per dirham of principal. The floating side is worth 1 at the reset under this model. Receiving something worth 1 and owing 1.09 gives a swap value of −0.09 per dirham. On AED 6 million that is −540,000. With full cash collateral the dealer asks you to post 540,000 now. The number differs from the annual payment above because it prices **all remaining payments**.

```python
def stress(rate, notional, payment_draw):
    swap = notional * (1 - bond(rate) / face)
    change = equity_value(rate) - equity_value(coupon) + swap
    margin = max(0, -swap)
    return change, margin, payment_draw + margin

for size in (0, 6_000_000, 10_000_000):
    for rate in (0.07, 0.03):
        change, margin, required = stress(rate, size, 6_500_000)
        print(size, f"{rate:.0%}", "value change", round(change),
              "collateral", round(margin), "line needed", round(required))
```

Assume the dealer collects the full negative swap value in cash at the payment peak. We give no liquidity credit for positive marks. Posted collateral stays recoverable under the agreement, so subtracting it again from economic value would double-count the shock. The bond remains unavailable for sale or pledge over the weekend.

The full ten-million swap cancels the bond’s rate exposure but leaves the liability exposed. At 3% this hedge requires about AED 915,941 of cash collateral. A line sized exactly to the delayed payment draw would fail. Even the six-million hedge needs another AED 549,565.

## Submit a combined funding plan

The committee now tests rates of 8% and 2%. C01 is late. Include a separate AED 100,000 bridge transfer before the peak and preserve AED 500,000 in cash. The lender will consider a total line up to AED 8.15 million, quoted in increments of AED 50,000. Swap sizes are whole millions from zero through ten. The maximum permitted decline in economic equity is AED 200,000 under either shock.

Choose the smallest feasible line and a compatible hedge. The starter proposal is deliberately unhedged. Use the checker to diagnose it and revise both inputs. Passing checks feasibility. To establish the minimum, try the next smaller line. Record what must happen if the lender declines the increase from the current four-million commitment.

```python
payment_need = 6_500_000 + 100_000 + 500_000

def grade(swap_millions, line_aed):
    if type(swap_millions) is not int or not 0 <= swap_millions <= 10:
        raise ValueError("Choose a whole number of millions from 0 to 10")
    if not 0 <= line_aed <= 8_150_000 or line_aed % 50_000:
        raise ValueError("Use increments of AED 50,000 within the lender cap")
    losses, needs = [], []
    for rate in (0.08, 0.02):
        change, margin, need = stress(rate, swap_millions * 1_000_000, payment_need)
        losses.append(max(0, -change))
        needs.append(need)
        print(f"{rate:.0%}", "value headroom", round(200_000 + change),
              "cash headroom", round(line_aed - need))
    passed = max(losses) <= 200_000 and max(needs) <= line_aed
    print("Both limits met" if passed else "Revise the proposal")
    return passed, max(losses), max(needs)

hedge_millions, proposed_line = 0, 7_100_000
passed, worst_loss, worst_need = grade(hedge_millions, proposed_line)
```

<details><summary>Check a feasible proposal and its neighbours</summary>

Seven million of swap notional limits the loss at 8% to about AED 137,122. At 2% it requires AED 989,826 collateral. Total cash needed reaches AED 8,089,826, so request AED 8.10 million. Six million of hedge loses AED 256,903 in the rising-rate test. Eight million needs more than AED 8.23 million in the falling-rate test. Loss in the rising shock decreases with hedge size, while collateral in the falling shock increases. These adjacent failures rule out all other permitted sizes.

</details>

```python
metrics = dict(hedge_aed=hedge_millions * 1_000_000, proposed_line_aed=proposed_line,
               worst_loss_aed=round(worst_loss, 2), worst_cash_need_aed=round(worst_need, 2),
               limits_met=passed)
```

<details><summary>If the bond gained exactly what the swap lost, could Treasury still run out of cash?</summary>
<p>Yes. The bond gain changes a valuation today. The collateral call requires spendable money by a deadline. Check whether you could actually sell or borrow against the asset in time before using the gain in the cash plan.</p>
</details>

**Turn the stress test around.** Instead of picking a shock, ask how little would have to change to break the worked plan. With an AED 8.10 million line and about 8,089,826 required, there is only about 10,174 left. An additional AED 11,000 collateral call would already exceed the line. This is **reverse stress testing**. Ask which other positions can demand cash at the same time.

**Move on when** you can defend a hedge and a committed line under both shocks and explain why next year’s income, today’s value and Saturday’s cash differ. Defer uneven yield curves and dealer-specific collateral conventions.

**Decision note.** Give the committee your combined plan, its narrowest cash cushion and a stop condition. Identify which payment or lending assumption you would revisit first if funding falls short.

**Mental model.** Follow the dates on which prices reset, values change and cash moves. A hedge can protect one of those measures while putting pressure on another.
