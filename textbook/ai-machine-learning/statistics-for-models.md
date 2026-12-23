# How much can two sales tell us?

Two sales of $300,000 and $400,000 average $350,000. Both are on the most expensive street. How well does that estimate describe the town?

## Which homes did we get to see?

**Variability** is how much an estimate moves across repeated samples. **Bias** is how far its long-run average is from the quantity you want. More sales from the same street can stabilize its average while leaving it too high for the town. Sample across streets and represent each type of home in the right proportion.

## Which estimate came closer?

Use 100 later sales. For each home, subtract the forest’s absolute error from the line’s. On a home where the line misses by $40,000 and the forest by $25,000, record +$15,000. If the forest misses by $5,000 more on the next home, record −$5,000. This **paired comparison** tests both models on the same easy and difficult homes.

## Why divide by ten?

Suppose the average saving is $10,000 and the **standard deviation** across homes is $30,000. For independent observations with the same variance, the variance of the mean is the individual variance divided by the sample size. The **standard error** estimates how far the mean typically moves across samples.

`$30,000 / √100 = $3,000`

With a reasonable normal approximation, use about two standard errors on either side. The result is a **95% confidence interval** of roughly $4,000 to $16,000 for the average saving. Under the assumptions, this procedure covers the true average in about 95% of repeated studies. A single home can still favor the line.

## What if 50 sales came from one building?

A renovation can affect all 50 sales together. Treating them as independent can make the interval too narrow. For a **cluster bootstrap**, resample whole buildings with replacement and recompute the paired average each time, keeping each building’s sales together. With only two buildings, collect more independent buildings before relying on the interval.
