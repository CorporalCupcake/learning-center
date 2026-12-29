# Can a hedge protect equity without breaking the cash plan?

The bank receives AED 500,000 every year on a bond. This year it pays AED 400,000 to borrow the money that helps fund it. Next year the lender could ask for AED 560,000. The bank would go from earning AED 100,000 to losing AED 60,000 a year on the interest alone.

Treasury can enter an agreement that pays the bank when rates rise above 5%. The catch is that if rates fall, the dealer may ask the bank to post cash just before Saturday’s payout. How much protection can the bank afford?

## Look at two clocks

Imagine lending for five years while fixing the price of your own borrowing for only one year. Your borrower can keep paying exactly what was promised while your lender asks for more next year. The mismatch comes from **when each side can change its rate**. A bond here is a promise to pay interest each year and return the original amount, the principal, at the end. Each periodic interest payment is a coupon.

Asset and liability management (ALM) studies how the timing and pricing of a bank’s assets and funding interact. Isolate one slice of the bank in AED, ignoring credit losses and transaction costs.

| Position | Contract |
|---|---|
| Bond asset | AED 10 million principal, annual 5% coupon, principal returned at year five |
| Term funding liability | Borrow AED 8 million at 5%, repay AED 8.4 million at year one |
| Equity funding | Remaining AED 2 million, no contractual interest |

In year one the bank earns 10,000,000 × 5% = AED 500,000 of coupon income and pays 8,000,000 × 5% = AED 400,000 of interest. The bank still has to find eight million to repay principal. Suppose it can refinance the same amount for another year at 7%. Next year’s interest expense rises to 8,000,000 × 7% = AED 560,000. The difference between interest earned and interest paid is **net interest income**. It falls from 500,000 − 400,000 = 100,000 to 500,000 − 560,000 = −60,000. The bond continues paying exactly as promised.

The second clock is **economic value today**. Imagine selling the bond immediately after market rates rise. A buyer could earn more elsewhere, so the price must fall. Discount each promised payment at the new market rate. A payment due in year five is divided by five years of compounded growth. Assume one flat annual rate across maturities and value the book just before the first accrual period.

Work backwards through one coupon. At 7%, AED 500,000 due in a year is worth 500,000 ÷ 1.07 ≈ 467,290 today. For a coupon due in two years divide again to get about 436,719. Repeat the division once for every year until payment. Count the final coupon and the repayment of principal separately.

| Payment | Year received | Value today at 7%, in AED |
|---|---:|---:|
| First coupon | 1 | 467,290 |
| Second coupon | 2 | 436,719 |
| Third coupon | 3 | 408,149 |
| Fourth coupon | 4 | 381,448 |
| Fifth coupon | 5 | 356,493 |
| Principal | 5 | 7,129,862 |
| **Whole bond** | | **9,179,961** |

The bank’s own repayment is due in one year. At 7% its value today is 8,400,000 ÷ 1.07 ≈ 7,850,467. Subtract this obligation from the bond’s value to find the economic value left for the owners. We calculate with unrounded figures throughout and round each result to the nearest dirham.

| Market rate | Bond today | Debt today | Economic value of equity | Change from 5% |
|---|---:|---:|---:|---:|
| 5% | 10,000,000 | 8,000,000 | 2,000,000 | 0 |
| 7% | 9,179,961 | 7,850,467 | 1,329,493 | −670,507 |
| 3% | 10,915,941 | 8,155,340 | 2,760,602 | +760,602 |

At 7% both present values fall. The longer asset loses about AED 820,039 while the shorter obligation becomes about AED 149,533 cheaper in present value. The net drop of AED 670,507 occurs in the valuation immediately. The contractual repayment remains AED 8.4 million. Selling the bond, recognising an accounting loss and paying the lender are separate events.

## Change the rate exposure

What could offset a rise in the bank’s funding cost? Imagine a second agreement on AED 6 million. At a 7% reset you receive 420,000 and owe 300,000, leaving +120,000 for a full year. At 3% you receive 180,000 and owe the same 300,000, leaving −120,000. You exchanged two interest calculations. No one lent the bank another six million.

Using a second contract to offset a risk is called **hedging**. In this **pay-fixed swap** the bank pays 5% and receives a floating rate on an agreed notional amount for five years. The notional sets the interest amounts and never changes hands. At a floating reset of 7%, a six-million swap earns a net AED 120,000 over a full year at that rate. This can offset the increase in refinancing cost.

For today’s valuation, imagine a floating-rate bond received and a fixed-rate bond delivered. Equal principal exchanges cancel. When the floating rate resets, its interest matches the market rate. In this example we use that same rate to discount its payments, so the floating bond is worth its principal at the reset. The fixed bond has the same terms as our asset. Hence the swap value is the notional times one minus the fixed bond price per dirham of face value.

Suppose the fixed bond trades at 1.09 per dirham of principal. The floating side is worth 1 at the reset under this model. Receiving something worth 1 and owing 1.09 gives a swap value of −0.09 per dirham. On AED 6 million that is −540,000. With full cash collateral the dealer asks you to post 540,000 now. The number differs from the annual payment above because it prices **all remaining payments**.

The dealer collects the full negative swap value in cash at the payment peak. This request for security is a **collateral call**. A positive swap value earns no immediate cash in our plan. Posted collateral stays recoverable under our agreement, so subtracting it again from economic value would double-count the shock. The bond remains unavailable for sale or pledge over the weekend.

At 3%, use the bond’s value before rounding. Each dirham of principal is worth 10,915,941.44 ÷ 10,000,000 ≈ 1.09159414. The six-million swap is worth 6,000,000 × (1 − 1.09159414) ≈ −549,565. The bank still gains 760,602 − 549,565 = **AED 211,037** in economic value. Yet it needs **AED 549,565 in cash** for the dealer.

The full ten-million swap cancels the bond’s rate exposure but leaves the liability exposed. At 3% this hedge requires about AED 915,941 of cash collateral. A line sized exactly to the delayed payment draw would fail with either hedge.

## Which combination survives Saturday?

Bring the earlier decisions together. The receipt is late. Assume Credit has approved a resized facility. The bank allows the first AED 100,000 bridge transfer and wants AED 500,000 left in cash. Before any collateral call, the total line needed is 6,500,000 + 100,000 + 500,000 = **AED 7,100,000**.

The committee now considers two larger rate moves, to 8% and to 2%. It will accept a decline in economic equity of at most AED 200,000 in either case. The lender offers lines up to AED 8.15 million in steps of AED 50,000. The swap can be any whole number of millions from zero to ten.

Start with no hedge. At 8% the loss of AED 975,591 is too large. Adding protection reduces this loss. At 2% each extra million of protection increases the collateral bill. Look for the smallest hedge that passes the first test, then check whether the bank can fund it.

| Swap size | Equity change at 8% | Equity change at 2% | Cash needed at 2%, including collateral |
|---|---:|---:|---:|
| None | −975,591 | +1,178,744 | 7,100,000 |
| AED 6 million | −256,903 | +330,321 | 7,948,423 |
| **AED 7 million** | **−137,122** | **+188,917** | **8,089,826** |
| AED 8 million | −17,340 | +47,513 | 8,231,230 |

At 8% every hedge in the table has a positive value. The dealer asks for no cash, so all four plans require AED 7,100,000. At 2% the seven-million hedge needs more cash than the unhedged plan. Can the lender cover it?

<details><summary>Trace the seven-million row and check the next smaller line</summary>
<p>At 8% the bond falls to AED 8,802,187. The swap gains 7,000,000 × (1 − 8,802,187 ÷ 10,000,000) ≈ AED 838,469. Subtract the unhedged loss of 975,591 to get a net change of about −137,122. The loss stays within 200,000.</p>
<p>At 2% the bond rises to about AED 11,414,038. The same swap calculation with the higher bond price gives a loss of about AED 989,826. The dealer asks for that amount in cash. Treasury needs 7,100,000 + 989,826 = 8,089,826.</p>
<p>A line of 8,050,000 falls short by about 39,826. The next available size is 8,100,000, leaving just 10,174 above the planned need. A six-million hedge fails the loss test and anything smaller loses even more at 8%. An eight-million hedge exceeds the lender’s cap and anything larger demands even more cash at 2%.</p>
</details>

<details><summary>If the bond gained exactly what the swap lost, could Treasury still run out of cash?</summary>
<p>Yes. The bond gain changes a valuation today. The collateral call requires spendable money by a deadline. Check whether you could actually sell or borrow against the asset in time before using the gain in the cash plan.</p>
</details>

**Turn the stress test around.** Instead of picking a shock, ask how little would have to change to break the worked plan. With an AED 8.10 million line and about 8,089,826 required, there is only about 10,174 left. An additional AED 11,000 collateral call would already exceed the line. This is **reverse stress testing**. Ask which other positions can demand cash at the same time.

## The weekend funding plan

**Recommendation to the committee.** Under the assumptions in this case, pair a seven-million pay-fixed swap with an AED 8.10 million committed line. This allows for a late receipt, the first bridge transfer, the required cash buffer and the dealer’s collateral call. The narrowest cushion above those needs is about AED 10,174.

**Condition for proceeding.** The current line is only AED 4 million. Confirm the increase and its availability before the cutoff. If the lender declines, hold the new bridge commitment and hedge, then escalate the payment funding gap. Even without the new loan or swap, a delayed receipt and the cash buffer require AED 7 million.

**Move on when** you can explain how the bank can gain value while running short of cash, and which limit rules out each neighbouring hedge size.

**Mental model.** Follow the dates on which prices reset, values change and cash moves. A hedge can protect one of those measures while putting pressure on another.
