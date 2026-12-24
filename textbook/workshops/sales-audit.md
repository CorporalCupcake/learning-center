Data science • Explore, visualise, model and validate the same sales
# Does a better chart lead to a better prediction?

Take the four cleaned sales. Oak, Elm and Ash each have a known area. Pine cost $420,000 and has no area. Would you use the three complete records to forecast the price of another home?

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

Why 10? Measure area in hundreds relative to 1,700. The values are −1, 0, 1. Multiply each by its price and add to get −360 + 0 + 380 = 20. Divide by the sum of the squared area offsets, 2. That gives the least-squares slope.

## Now open the next two sales

| Home | Area | Sale | Mean prediction | Line prediction |
|---|---:|---:|---:|---:|
| Fir | 1,900 | 390 | 366.7 | 386.7 |
| Palm | 1,500 | 370 | 366.7 | 346.7 |

The line looks much better on Fir. Which rule wins across both homes? What if the expensive missing record was systematically different?

## Check your reasoning

Both miss by about 13.3 on average in absolute terms. Each has one small and one large miss. A convincing chart did not settle the choice. Both new homes are outside the original area range.

Record the share of homes you could score, the date split, the baseline and each error. For homes like Pine, evaluate a separate fallback using information available at prediction time. Compare the entire procedure on more later sales before choosing it.
