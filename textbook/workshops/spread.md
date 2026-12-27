Descriptive statistics • Mean, median, mode, percentiles, IQR, variance and standard deviation
# Would you quote the same price on both streets?

Keep Pine for a question about prices alone. Our four sales were 360, 360, 380 and 420 in thousands of dollars. Every home on another street sold for 380. Both averages are 380. What information about the next possible sale have we lost by quoting only the average?

On the second street, every recorded sale matched that guess. On the first you would have missed by 20, 20, 0 and 40. A single average lost something you care about. Let’s put it back.

## What counts as a typical sale?

Pool the first street’s 1,520 and divide it equally among four homes. Each gets 380. That’s the **mean**. Use it if you need a per-home figure that preserves the total.

Line up the four prices. The middle pair is 360 and 380. Their midpoint is 370, the **median**. The most frequent price, the **mode**, is 360. These answers differ because each answers a different question.

A **distribution** shows which prices occurred and how often. Here half the observations are at 360, one quarter at 380 and one quarter at 420. The distance from the lowest to the highest, or **range**, is 60.

## How far apart are the middle prices?

Split the ordered list into two halves. The middle of the lower half is 360. The middle of the upper half is 400. Those are the first and third **quartiles** under this convention. Their difference of 40 is the **interquartile range**.

A **percentile** marks a position in the ordered data. The quartiles above estimate the 25th and 75th percentiles. With only four observations, different conventions for placing a point between prices can give visibly different answers. State which one you use.

## Why square the differences?

Subtract the mean from each sale. You get −20, −20, 0 and +40. Add them and the answer is zero. That would make the street look as uniform as the second one.

We could ignore signs and average the distances. That gives 20. If a miss of 40 should count more than twice as much as a miss of 20, square each difference first. The last row now counts as much as four misses of 20.

| Price | Difference from 380 | Squared difference |
|---:|---:|---:|
| 360 | −20 | 400 |
| 360 | −20 | 400 |
| 380 | 0 | 0 |
| 420 | 40 | 1,600 |

Average the last column to get 600. That is the **variance** of these four sales, in squared units. Take the square root to get about 24.5. This **standard deviation** puts the spread back in the same units as price, about $24,500.

## Why might someone divide by three?

We just described all four recorded sales. Suppose instead they’re an independent random sample and we want to estimate the variance across a much larger population.

Using their own mean makes the sample look a little tighter than it would look around the unknown population mean. Once you know three deviations, the fourth is fixed because they sum to zero. That leaves three free deviations. Dividing 2,400 by three gives 800, the usual corrected estimate of the population variance under random sampling. Its square root is about 28.3.

## Change just Pine’s sale

Raise Pine’s 420 to 500. Before you move the slider, predict which moves more, the mean or the median. At 500, the mean becomes 400 while the median stays at 370. The display describes all four observed sales, so it divides by four.

Moving the lowest sale down and the highest up by equal amounts leaves the total unchanged. The average cannot show that move. A measure based on distances from the centre can.

## What if Pine sold for 600?

What would you quote as the middle price? How much money would you miss across the four sales if you multiplied that price by four?

## Check your reasoning

The middle two stay at 360 and 380. The median stays at 370. The total becomes 1,700 and the mean rises to 425. Multiplying the median by four gives 1,480, which is 220 short. The median still describes the middle of the list. The mean is the one that recovers the total.
