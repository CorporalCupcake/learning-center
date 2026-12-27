# How much can two sales tell us?

With two sales we could draw a line that missed neither. Now replace one of the sales. Would we still estimate the same amount per square foot?

Suppose the two homes that sold for $300,000 and $400,000 both sit on the town’s most expensive street. Would you quote $350,000 for the whole town?

## Which homes did we get to see?

Take more sales from that street. The average may settle down and still be too high. How much it moves between samples is **variability**. How far its long-run average misses the town value is **bias**. Sample across streets in the right proportions.

## Which estimate came closer?

On one home the line misses by $40,000 and the forest by $25,000. Subtract the forest’s absolute miss from the line’s. Record the $15,000 reduction in error as a saving. No money has changed hands. If the forest does $5,000 worse on the next, record −$5,000. Repeat for 100 later homes. This **paired comparison** gives both models the same easy and difficult sales.

## Why divide by ten?

Suppose savings average $10,000 with a typical spread, or **standard deviation**, of $30,000. Imagine drawing a fresh group of 100 sales and computing the average again. Individual surprises can partly cancel. For independent sales with the same spread, adding 100 of them multiplies the squared spread (the **variance**) by 100. Dividing that sum by 100 to get an average divides its variance by 100². That leaves 1/100 of the original variance, or 1/10 of the spread.

`$30,000 ÷ √100 = $3,000`

The square root asks which positive number multiplied by itself gives 100. That’s ten, so dividing $30,000 by ten gives $3,000. This is the estimated **standard error** of the average saving.

Suppose averages from repeated samples follow a roughly bell-shaped normal distribution. About 95% of those averages lie within roughly two standard errors of the true mean. Use twice our estimate, 2 × $3,000 = $6,000, as a margin around $10,000. Subtract the margin to get $4,000 and add it to get $16,000. This is an approximate **95% confidence interval**. Repeating this procedure covers the true average about 95% of the time under those assumptions. The interval describes uncertainty about the **mean saving**. It gives no range for the next individual sale. An individual home can still favour the line.

Separate uncertainty about the fitted rate from variation in the next price. More comparable sales can help pin down the rate even when two equally sized homes still sell for different prices.

## What if 50 sales came from one building?

A renovation could move all 50 together. Counting them as independent could make the interval too narrow. Resample whole buildings with replacement, keeping their sales together. Recompute the average each time. This **cluster bootstrap** needs enough independent buildings. Two won’t do.
