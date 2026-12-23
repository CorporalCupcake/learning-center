# How much can two sales tell us?

Two homes sold for $300,000 and $400,000. Both sit on the town’s most expensive street. Would you quote $350,000 for the whole town?

## Which homes did we get to see?

Take more sales from that street. The average may settle down and still be too high. How much it moves between samples is **variability**. How far its long-run average misses the town value is **bias**. Sample across streets in the right proportions.

## Which estimate came closer?

On one home the line misses by $40,000 and the forest by $25,000. Record a $15,000 saving. If the forest does $5,000 worse on the next, record −$5,000. Repeat for 100 later homes. This **paired comparison** gives both models the same easy and difficult sales.

## Why divide by ten?

Suppose savings average $10,000 with a typical spread, or **standard deviation**, of $30,000. Imagine drawing a fresh group of 100 sales and computing the average again. Individual surprises can partly cancel. For independent sales with the same spread, adding 100 of them multiplies the squared spread (the **variance**) by 100. Dividing that sum by 100 to get an average divides its variance by 100². That leaves 1/100 of the original variance, or 1/10 of the spread.

`$30,000 ÷ √100 = $3,000`

That’s the estimated **standard error**. With a reasonable normal approximation, go about two such errors either way. The **95% confidence interval** runs from roughly $4,000 to $16,000. Repeating this procedure covers the true average about 95% of the time under those assumptions. Individual homes can still favour the line.

## What if 50 sales came from one building?

A renovation could move all 50 together. Counting them as independent could make the interval too narrow. Resample whole buildings with replacement, keeping their sales together. Recompute the average each time. This **cluster bootstrap** needs enough independent buildings. Two won’t do.
