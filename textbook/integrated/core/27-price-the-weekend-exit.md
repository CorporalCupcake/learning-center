# Can the partner convert Harbor into enough dirhams by Saturday?

The partner owes AED 100,000 on PAY-024 and holds 27,247.96 Harbor against that invoice. The issuer’s redemption window is closed. An exchange shows a price of USD 0.999. The partner says the shortfall is negligible. How much cash could it actually raise?

You’ll build a quote for the **whole** order, test weekend capacity and compare the supplier’s experience with the existing route. All prices and times are fictional. Ignore trading fees initially so you can isolate the effect of order size.

## Ask how much the buyer wants

A buyer offers 0.999 dollars for each of the first 200,000 Harbor. A second offers 0.995 for the next 300,000. Selling 250,000 uses all of the first offer and 50,000 of the next. You receive 199,800 + 49,750 = 249,550 dollars. Dividing by 250,000 gives an average of 0.9982.

This list of offers is the buy side of an **order book**. Each offer is a **bid**. The quantities available at each price are the market’s **depth**. The difference between an expected execution price and the one you achieve is **slippage**. Even if no price changes while you trade, crossing several levels can lower your average.

The partner groups many invoices into a batch of one million Harbor. Decide whether the displayed price is good enough for the batch.

```python
from decimal import Decimal as D

bids = [(200_000, D("0.999")), (300_000, D("0.995")), (500_000, D("0.980"))]
invoice_units = D("27247.96")
fx = D("3.67")
invoice_aed = D("100000")
print("AED at the target price", invoice_units * fx)
print("AED if the first bid covers this invoice", invoice_units * bids[0][1] * fx)
```

**Your build.** Fill from the highest bid down, using no more than the quantity still needed or the amount that buyer accepts. Return two values, dollars raised and tokens left unsold. Use `D("0")` for a precise decimal zero. `sorted(levels, key=lambda level: level[1], reverse=True)` sorts by price even when quotes arrive out of order. The starter assumes one buyer will take everything.

```python
def sell(units, levels):
    if not levels:
        return D("0"), units
    return units * levels[0][1], 0  # Respect depth and report any unfilled amount.

orders = [invoice_units, 250_000, 1_000_000, 1_100_000]
for quantity in orders:
    usd, left = sell(quantity, bids)
    print("Requested", quantity, "USD", usd, "unsold", left)

probes = [(100, [], (D("0"), 100)),
          (250_000, bids, (D("249550"), 0)),
          (1_100_000, bids, (D("988300"), 100_000)),
          (100, bids[::-1], (D("99.90"), 0)),
          (120, [(50, D("0.97")), (50, D("0.99"))], (D("98"), 20))]
failed = [quantity for quantity, levels, answer in probes if sell(quantity, levels) != answer]
print("Investigate these quantities", failed)
```

<details><summary>Check your implementation and the batch price</summary>
<pre>def sell(units, levels):
    cash = D("0")
    for size, price in sorted(levels, key=lambda level: level[1], reverse=True):
        take = min(units, size)
        cash += take * price
        units -= take
        if units == 0:
            break
    return cash, units</pre>
<p>The million raises 199,800 + 298,500 + 490,000 = 988,300 dollars. An unlimited first bid would have predicted 999,000, overstating proceeds by 10,700. At 1.1 million, 100,000 tokens have no buyer here. Those tokens are still inventory. Do not report a completed sale.</p>
</details>

## Where does the loss land?

For one invoice, the first bid covers the entire quantity. The partner receives about AED 99,900.01 after conversion. The supplier is still owed 100,000. Assume the partner guaranteed that amount, so it must fund the difference. The partner’s ability to perform is now a risk for the bank.

**Stress the exit.** Remove the best bid. Next remove the second too. Start each test with a fresh market. If everyone sells at once, those quantities cannot be reused across customers.

```python
for book in (bids, bids[1:], bids[2:]):
    dollars, unsold = sell(invoice_units, book)
    gap = max(D("0"), invoice_aed - dollars * fx)
    print("Top bid", book[0][1], "AED to find", round(gap, 2), "unsold Harbor", unsold)
batch_usd, remainder = sell(1_000_000, bids)
```

A sustained departure from the target price is a **depeg**. If eligible buyers can buy cheaply and redeem at one dollar, that trade can pull the price back towards one. Waiting, fees, limits and doubts about payment can consume the gain. A price gap can reflect a closed exit or a permanent loss. Workshop 26 gives you tests for both.

<details><summary>What if a decentralised exchange quotes a pool instead?</summary>
<p>Consider a simplified pool with 1,000 Harbor and 1,000 units of a second token worth USD 1 each. It keeps the product of balances at 1,000,000 before fees. You add 100 Harbor. The other balance must fall to 1,000,000 ÷ 1,100 ≈ 909.09. You receive only 90.91 units, about 0.9091 per Harbor. Selling into this pool changes the price as you trade.</p>
<p>This is one automated market maker design. In decentralised finance, or DeFi, a lending program might rely on an external price feed called an oracle to value pledged collateral. If a loan of 95 is backed by those 100 Harbor, a price feed of one suggests coverage. Liquidating into this pool raises only 90.91 before fees. A lender needs an executable exit for the full size.</p>
</details>

## Does the partner have the right currency at the right hour?

Imagine the exchange accepts a sale immediately but only releases the dollars on Monday. A quoted conversion rate does not put any dirhams in Saturday’s account. Sending one currency before receiving the other creates **FX settlement risk**. A payment-versus-payment arrangement links settlement of the two currencies so one settles only if the other does. Check which legs a particular arrangement covers.

The partner puts AED 1,440,000 in place before the weekend. This is **prefunding**. It has already promised 12 invoices of 100,000 each. Treasury protects a fixed 240,000 cushion. Three more invoices arrive. Predict how many can be accepted if the cushion must stay intact, then if Treasury explicitly releases it.

```python
def capacity(opening, committed, protected, amount):
    free = max(0, opening - committed - protected)
    return free // amount

protected_slots = capacity(1_440_000, 1_200_000, 240_000, 100_000)
released_slots = capacity(1_440_000, 1_200_000, 0, 100_000)
print("Extra whole invoices", protected_slots, "or with approval", released_slots)
```

The account may show 1.44 million while every dirham is committed or protected. Releasing the buffer buys two more payments, with 40,000 left. Even a fully funded issuer cannot change this constraint without getting spendable AED to the partner by the deadline.

## Compare routes on the same clock

Start both clocks when a complete and funded instruction is accepted. Stop when the supplier can use every dirham. Compare costs above a common SAR 102,000 benchmark. The table uses firm customer quotes in a separate example. Keep the partner’s market losses from the previous test separate unless the agreement passes them on.

```python
import pandas as pd

# The columns describe consecutive stages in this example.
routes = pd.DataFrame([
    ("Existing", 100, 0, 0, 0, 125),
    ("Harbor", 20, 2, 50, 0, 70 + 5 + 35),
    ("Payout hold", 20, 2, 50, 180, 110),
    ("Hold and repair", 20, 2, 50, 180 + 60, 110 + 45),
], columns=["route", "processing", "network", "exit", "extra", "cost_sar"]).set_index("route")
routes["minutes"] = routes[["processing", "network", "exit", "extra"]].sum(axis=1)
routes["minutes_saved"] = routes.loc["Existing", "minutes"] - routes.minutes
routes["sar_saved"] = routes.loc["Existing", "cost_sar"] - routes.cost_sar
print(routes[["minutes", "cost_sar", "minutes_saved", "sar_saved"]])

metrics = dict(depth_checked=not failed and remainder == 0, batch_proceeds_usd=float(batch_usd),
               protected_slots=protected_slots, released_slots=released_slots,
               normal_minutes=int(routes.loc["Harbor", "minutes"]),
               repair_minutes=int(routes.loc["Hold and repair", "minutes"]),
               normal_saving_sar=int(routes.loc["Harbor", "sar_saved"]))
```

<details><summary>The network stayed at two minutes. Why did the decision change?</summary>
<p>The normal route takes 72 minutes, saving 28 minutes and SAR 15. With the hold and repair it takes 312 minutes and costs SAR 155 above benchmark, losing 212 minutes and SAR 30 against the existing route. These are scenarios. You need their frequencies and the unresolved cases to estimate actual service quality.</p>
</details>

**Decision note.** Give the partner a maximum order size at the first bid, the weekend capacity with the buffer protected and a fair definition of delivery time. Name the party carrying the conversion loss.

**Move on when** your function reports partial sales correctly and you can distinguish a quoted price, an executable sale and cash available to the supplier.

**Mental model.** Price the entire order, follow each currency to its usable balance and time the complete service. The fastest step tells you little about a blocked exit.
