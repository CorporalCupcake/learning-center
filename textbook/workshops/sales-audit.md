Data science • Explore, visualise, model and validate the same sales
# Does a better chart lead to a better prediction?

Return to the four cleaned sales. Pine sold for $420,000. We tried 1,400 square feet in a hypothetical comparison, but its actual area is still unknown. Oak, Elm and Ash have both measurements. Which rows can support a claim about price and size?

## Look at the points before fitting anything

Plot area from left to right and price vertically. Each dot below represents a sale, with prices in thousands.

```text
380 |                   ● Oak
370 |
360 | ● Elm    ● Ash
    +-----------------------
      1600     1700     1800   ft²
```

We can see that moving 100 square feet to the right adds nothing for the first pair and 20 for the second. The three points suggest a rising trend, but the most expensive home is missing from the picture. Checking patterns, exceptions and what cannot be plotted is **exploratory data analysis**.

## Build two predictions before looking ahead

The three complete homes average about 366.7. Use that as the simple prediction. A fitted straight line through the same sample rises 10 per 100 square feet. At 1,700 it passes through the average. At 1,900 it predicts about 386.7.

You can check the rise from the endpoints. Oak sold for 20 more than Elm across two steps of 100 square feet. Ash sits at the middle area, so changing the slope around that centre cannot change its prediction. The slope that balances the two outside errors rises by 20 ÷ 2 = 10.

How does that connect with the products in our correlation calculation? Measure area in hundreds relative to 1,700. The values are −1, 0, 1. Multiply each by its price and add to get −360 + 0 + 380 = 20. Divide by the sum of the squared area offsets, 2. That gives the least-squares slope.

Moving a point in a hypothetical exercise changes the line you see. It does not add an observation to the original file. Restore the missing value before evaluating a rule meant for actual sales.

## Now open the next two sales

| Home | Area | Sale | Mean prediction | Line prediction |
|---|---:|---:|---:|---:|
| Fir | 1,900 | 390 | 366.7 | 386.7 |
| Palm | 1,500 | 370 | 366.7 | 346.7 |

The line looks much better on Fir. Which rule wins across both homes? What if the expensive missing record was systematically different?

## Check your reasoning

The mean misses by 23.3 and 3.3. The line misses by 3.3 and 23.3. Adding either pair and dividing by two gives about 13.3 thousand dollars. Each has one small and one large miss. A convincing chart did not settle the choice. Both new homes are outside the original area range.

Record the share of homes you could score, the date split, the baseline and each error. For homes like Pine, evaluate a separate fallback using information available at prediction time. Compare the entire procedure on more later sales before choosing it.
