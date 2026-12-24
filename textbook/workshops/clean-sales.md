Data science • Clean a messy table and test the result in Python
# Why did four sales turn into five?

Oak sold once. Its price was corrected the next morning. Pine sold but the area is missing. Elm and Ash happen to have the same price. How many homes belong in the average?

| Home | Revision | Area in ft² | Price in thousands |
|---|---:|---:|---:|
| Oak | 1 | 1,500 | 350 |
| Pine | 1 | — | 420 |
| Oak | 2 | 1,800 | 380 |
| Elm | 1 | 1,600 | 360 |
| Ash | 1 | 1,700 | 360 |

## Decide what one row should mean

Today’s report needs one row per sale. For this small file each name identifies one sale. Keep Oak’s most recent revision. Keep Elm and Ash separately. Removing duplicate prices would erase a real sale.

The five raw prices average 374. The four current sales average 380. Both answers came from the same file. The question determined which records counted.

## What do we do with Pine?

Keep Pine in the average price. Leave its area unknown. A zero would claim we measured an area of zero. Dropping the entire record would silently change the average price to about 366.7.

These decisions are **data cleaning**. Writing down the meaning of each row, its key, units and allowed missing values gives you a **data dictionary**.

## Can we repeat it tomorrow?

```python
rows = [
    ("Oak", 1, 1500, 350), ("Pine", 1, None, 420),
    ("Oak", 2, 1800, 380), ("Elm", 1, 1600, 360),
    ("Ash", 1, 1700, 360)
]

def latest(rows):
    result = {}
    for home, revision, area, price in rows:
        if home not in result or revision > result[home][0]:
            result[home] = (revision, area, price)
    return result

sales = latest(rows)
assert len(sales) == 4
assert sum(p for r, a, p in sales.values()) / len(sales) == 380
assert latest(reversed(rows)) == sales
```

The dictionary holds the highest revision seen for each home. Reversing the input checks that arrival order does not decide which record wins.

## What would break this rule?

Another file contains two copies of Oak revision 2 with different prices. Would the last test still pass? What if we wanted yesterday’s report?

## Check your reasoning

A tie with conflicting values makes the first arrival win. Flag the conflict and seek the source record before using either value. For yesterday’s report, filter to revisions available by yesterday’s deadline before choosing the latest one. In a real dataset use a sale ID so a home sold twice can contribute two sales.
