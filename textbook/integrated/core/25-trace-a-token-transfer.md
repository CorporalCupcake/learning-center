# The blockchain says success. Has the supplier been paid?

A Saudi importer owes a UAE supplier AED 100,000. The bank accepts invoice **PAY-024**. Two minutes after a partner submits its transfer, two green notifications arrive. The supplier still cannot use the money. What can you honestly tell the importer?

You’re building the investigation report for a fictional payment pilot. The partner uses Harbor, a token designed to track one US dollar. All records are simulated. Work offline with the supplied data. You need no wallet, keys or funds.

## Trace the thing that actually moves

Imagine I have SAR 500 at a bank. When I pay you SAR 100 at the same bank, it reduces what it owes me to 400 and increases what it owes you by 100. Its record of balances and changes is a **ledger**. If we bank separately, the banks also need a way to settle between themselves.

Now imagine sending one unit between two network addresses. Some networks have a built-in currency. Bitcoin’s native coin is BTC and Ethereum’s is ETH. A **cryptocurrency** uses digital records and cryptographic authorisation to control transfers. Holding a native coin generally gives you no promise from an issuer to exchange it for dollars. Harbor is a separate **token** whose units are tracked by a program on a host network. You can transfer Harbor and pay the network fee in a different asset.

In our pilot, several computers keep a common history of token transfers. That gives the parties one record to compare. It still leaves three different places to look.

<pre>Importer’s bank       →  Harbor network          →  Supplier’s bank
SAR funding accepted     Partner receives tokens    AED available to spend
Instruction PAY-024      Transfer event T9 / 3      Credit under payout P24
       known                      investigate                unknown</pre>

If one operator is trusted to run the whole service, a shared database might do the job more cheaply. Ask which parties need to check the same history independently. Also ask who can correct a mistake in the bank’s records. A shared history alone cannot compel a bank to deliver AED.

## Who can change a shared history?

Imagine two instructions using the same funds. Two computers may see them in opposite orders. Both can check that each instruction in isolation looks valid. They still need to agree which came first.

- A **wallet** helps someone authorise a transaction with a digital signature. The network can check authorisation for an address. The bank still needs evidence of the person behind it and their authority to pay this invoice. **Custody** asks who controls that signing ability and how approval and recovery work.
- A **node** checks the rules. A **block** groups ordered transactions and refers to the previous block through a compact digital fingerprint called a hash. Linking blocks gives a **blockchain**. Valid links alone do not choose between competing histories.
- **Consensus** is how participants converge on one history. Bitcoin uses proof of work, where miners expend computation to propose blocks. Ethereum uses proof of stake, where validators put value at risk and vote. A payment seen in a block can still be displaced before the network settles on the history.
- **Finality** asks when the relevant change can be relied on under the network’s rules and assumptions. Bitcoin confirmation policies manage a residual reversal risk. Ethereum has a [protocol finality mechanism](https://ethereum.org/en/developers/docs/consensus-mechanisms/pos/). In this replay a separate monitor supplies the accepted block and finality status. The receipt alone cannot establish them. Our two-minute example is a fictional service time. It is no estimate of Ethereum finality.

<details><summary>Does spending seven from ten always leave an account showing three?</summary>
<p>On Bitcoin, a wallet might spend a previously unspent output of ten and create two new outputs, seven to the seller and just under three back to the buyer after fees. On Ethereum, accounts have balances. A sender’s transaction sequence number, the nonce, helps order its transactions. For a token the balance can live inside a program on the network. The program is called a smart contract. Two programs can display the same token name while recording entirely different claims.</p>
</details>

## Read the receipt before matching the money

The approved ticket calls for **27,247.96 Harbor** to partner B. The agreed quote uses USD 1 per Harbor and AED 3.67 per USD. Multiplying gives AED 100,000.0132. The contract allocates the small rounding difference separately. The supplier is owed exactly AED 100,000.

Harbor uses six decimal places on network A. Just as 125 cents means 1.25 dollars, 27,247,960,000 base units mean 27,247.96 Harbor. Compare integers in the checks and convert only for display. The [ERC-20 token interface](https://eips.ethereum.org/EIPS/eip-20) distinguishes an approval to spend from a transfer. The export below contains already decoded event fields with shortened identifiers.

```python
from decimal import Decimal

ticket = dict(network="A", contract="HBR-A", sender="desk", recipient="partner-B",
              units=27_247_960_000, tx="T9", index=3)
event = dict(ticket, block="B81", status=1, kind="Transfer", final=True)
accepted = {"B81"}
print("Harbor", Decimal(ticket["units"]) / 10**6)
print("Quoted AED", Decimal(ticket["units"]) / 10**6 * Decimal("3.67"))

alerts = [
    ("delivery-1", event),
    ("delivery-2", event.copy()),
    ("delivery-3", dict(event, index=4, kind="Approval")),
    ("delivery-4", dict(event, network="C", contract="wrapped-HBR")),
]
for delivery, row in alerts:
    print(delivery, row["tx"], row["index"], row["network"], row["kind"])
```

The transaction identifier groups several possible events. Event 4 is different from event 3. A notification ID describes delivery of a message. Retrying delivery can create another ID for the very same event.

**Your repair.** The starter trusts every successful transaction. Match every field of the approved ticket, require a Transfer from the accepted history and wait for finality. Use `all(row.get(k) == value for k, value in expected.items())` to compare a group of fields. Missing evidence should fail the check.

```python
def matches(row, expected, blocks):
    return row.get("status") == 1  # Repair the evidence check.

probes = [
    (event, True), (dict(event, final=False), False),
    (dict(event, network="C"), False), (dict(event, contract="copy"), False),
    (dict(event, units=ticket["units"] - 1), False), (dict(event, recipient="other"), False),
    (dict(event, kind="Approval"), False), (dict(event, block="old"), False),
    (dict(event, status=0), False), (dict(event, index=4), False),
    (dict(event, sender="other"), False), (dict(event, tx="T8"), False),
    ({"status": 1}, False),
]
misses = [i for i, (row, expected) in enumerate(probes)
          if matches(row, ticket, accepted) != expected]
print("Unexpected results at list positions", misses)

def event_key(row):
    return tuple(row[k] for k in ("network", "contract", "block", "tx", "index"))

seen = {event_key(row) for _, row in alerts if matches(row, ticket, accepted)}
print("Distinct events passing your check", seen)
```

<details><summary>Why do I still see three events after removing duplicates?</summary>
<pre>def matches(row, expected, blocks):
    return (row.get("status") == 1 and row.get("kind") == "Transfer"
            and row.get("final") is True and row.get("block") in blocks
            and all(row.get(k) == v for k, v in expected.items()))</pre>
<p>A set removes repeated keys. It will happily retain a unique wrong event. Filter against the ticket first. You should see one event, with two deliveries. This assumes a trusted, consistent export. Conflicting versions of one event require investigation.</p>
</details>

## Why did the unsuccessful attempt cost money?

The partner also reports a failed attempt T8. Imagine a courier who travels to a locked building. The delivery fails but the journey consumed fuel. On Ethereum, **gas** measures computational work. A transaction that executes and reverts can consume gas while undoing the attempted token transfer.

A gas price of 20 gwei means 20 billionths of one ETH per gas unit. Use the actual gas used and effective price from each [transaction](https://ethereum.org/en/developers/docs/transactions/). Count the fee once per transaction, even if there are multiple events.

```python
receipts = [("T8", 0, 30_000, 20), ("T9", 1, 50_000, 20)]
fees = {tx: Decimal(used * gwei) / 10**9 for tx, status, used, gwei in receipts}
print("ETH per transaction", fees, "Total ETH", sum(fees.values()))
metrics = dict(receipt_checked=not misses and len(seen) == 1,
               unique_events=len(seen), notifications=len(alerts),
               total_fee_gwei=sum(used * price for _, _, used, price in receipts))
```

<details><summary>Would moving to a cheaper network settle the invoice?</summary>
<p>T8 consumed 0.0006 ETH and T9 consumed 0.001 ETH. A rollup can batch activity and settle results to another network, but withdrawal time can differ from the first receipt. A bridge may lock Harbor on A and issue a representation on C. If the payout partner accepts only A, a cheaper transfer on C may add another conversion or withdrawal. Check the route the partner can actually use.</p>
</details>

**Decision note.** State what the single matching event proves, what the supplier is owed, and which independent record you still need. Keep PAY-024 open until you investigate the payout.

**Move on when** you can reject an incorrect contract, recognise two deliveries of one event and explain why the supplier’s balance is still unknown.

**Mental model.** A receipt can establish a change on one ledger. Follow the claim through each handoff until the beneficiary can use the promised currency.
