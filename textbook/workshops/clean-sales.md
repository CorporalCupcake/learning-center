Data science • Identify observations, variables, missing values and duplicate records
# Why did four sales turn into five?

A month after the calls, Oak and Pine have sold. The next buyer needs comparable sales. Oak appears twice because its record was corrected the next morning. Should that correction count as another purchase?

| Home | Revision | Area in ft² | Price in thousands |
|---|---:|---:|---:|
| Oak | 1 | 1,500 | 350 |
| Pine | 1 | — | 420 |
| Oak | 2 | 1,800 | 380 |
| Elm | 1 | 1,600 | 360 |
| Ash | 1 | 1,700 | 360 |

Start with Oak. Its asking price was $410,000. The first sale entry says $350,000. The correction says $380,000. Only the last figure is the final sale price in this example. Pine’s missing area and the matching prices for Elm and Ash pose different questions.

## Decide what one row should mean

Today’s report needs one row per sale. For this small file each name identifies one sale. Keep Oak’s most recent revision. Keep Elm and Ash separately. Removing duplicate prices would erase a real sale.

In thousands of dollars the five entries total 1,870, so their average is 374. Remove the superseded 350. Now 1,520 ÷ 4 gives 380. Both answers came from the same file. The question determined which records counted.

## What do we do with Pine?

Keep Pine in the average price. Leave its area unknown. A zero would claim we measured an area of zero. Dropping the entire record would silently change the average price to about 366.7. The mean price would then describe only homes with recorded areas.

These decisions are **data cleaning**. Writing down the meaning of each row, its key, units and allowed missing values gives you a **data dictionary**.

## Which values can we average?

Look at Oak’s second entry. The name identifies a home. The revision tells you which entry came later. Area measures space and price records money. Those columns are **variables**. Each revised record is an **observation** of the sale at a particular point in time.

A revision of 2 is newer than 1, but the sale is not twice as recent. The order is meaningful. Dividing the numbers would be misleading. Compare that with a price of 400, which really is twice a price of 200 in the same currency.

Names are **categories**. Revision numbers give an **order**. Prices and areas are **quantitative** measurements. If we also counted bedrooms, the count would be **discrete** because bedrooms come in whole units. Area can vary continuously even if we round it to the nearest square foot.

## Can we repeat the cleaning tomorrow?

Keep the highest revision for each sale. Try reading the table from bottom to top. The four surviving prices should stay the same.

Ask for an audit of revisions instead of a report on completed sales. Both Oak rows now matter. The file stayed fixed. Changing the question changed what a row in the answer represents.

## What would break this rule?

Another file contains two copies of Oak revision 2 with different prices. Would reversing the order still give the same result? What if we wanted yesterday’s report?

## Check your reasoning

The highest revision no longer gives a unique answer. Keeping the first matching row would make the result depend on arrival order. Flag the conflict and seek the source record before using either value. For yesterday’s report, filter to revisions available by yesterday’s deadline before choosing the latest one. In a real dataset use a sale ID so a home sold twice can contribute two sales. Once we know which rows to keep, we still have to check whether the measurements in the same column use the same units.
