Scatterplots, covariance, Pearson and Spearman correlation, outliers and causation
# Do larger homes really sell for more?

The spread tells us how prices vary. Do prices move with area? Return Pine to its recorded sale price of 420 thousand. We still lack its area. Set it aside for this comparison and keep each of the other prices attached to its home as you sort by size.

| Home | Area in square feet | Price in thousands |
|---|---:|---:|
| Elm | 1,600 | 360 |
| Ash | 1,700 | 360 |
| Oak | 1,800 | 380 |

Elm to Ash adds 100 square feet and nothing to the price. Ash to Oak adds another 100 square feet and 20 to the price. How could you describe the overall pattern without claiming that every extra room guarantees a higher price?

## Which pairs move together?

Imagine a dot for each sale. Put area on the horizontal axis and price on the vertical axis. This is a **scatterplot**. Its first two points sit level and its third is up and to the right.

Draw a vertical line at the average area, 1,700. Draw a horizontal line at the average price of these three homes, about 366.7. Why not 380? Pine counted toward the first four-home average. Here we need both measurements for every dot.

Elm is below both averages. Oak is above both. Ash is exactly on the area line. That is a clue that larger areas tend to come with higher prices in this small sample.

## Can we measure that tendency?

Count area in hundreds of square feet. Subtract the average of each column, then multiply each home’s two differences together.

| Home | Area difference | Price difference | Product |
|---|---:|---:|---:|
| Elm | −1 | −6.67 | +6.67 |
| Ash | 0 | −6.67 | 0 |
| Oak | +1 | +13.33 | +13.33 |

The two positive products tell the story. Both measurements fell on the same side of their respective averages. An unusually large but cheap home would contribute a negative product.

For these three observed homes, the average product is 20 ÷ 3, about 6.67. That is their **covariance**. Switch area back to square feet and it becomes a hundred times larger. The homes haven’t changed.

## How can we remove the units?

Changing from hundreds to individual square feet also multiplies the spread of area by 100. Dividing by that spread cancels the change. Do the same for price. The calculation is 6.67 ÷ (0.816 × 9.43), using the standard deviations of area and price. You get about **0.87**. This is the **Pearson correlation**. We used a divisor of three throughout. Using the sample correction consistently for all three quantities gives the same correlation.

A value of +1 means the points lie on a rising straight line. A value of −1 means a falling straight line. Zero means no linear association. A curved pattern can still be strong. If every price is identical, its spread is zero and the correlation is undefined.

If you care about order, replace each measurement with its rank. Elm and Ash occupy the first two places by price. Give each the average rank (1 + 2) ÷ 2 = 1.5. In order of area, the price ranks are now 1.5, 1.5 and 3. Correlating the ranks gives **Spearman correlation**. It asks whether higher values generally go with higher values even when the steps are uneven.

## Would adding space to Elm raise its value?

Oak may be closer to a station. We have compared different homes. We still need evidence about how a comparable home would sell with and without the extra space before treating that pattern as the effect of an extension.

Try swapping the prices of the smallest and largest measured homes. The list of prices and the list of areas still have exactly the same averages. Their association changes because the pairings changed.

## Put Pine back

Suppose Pine’s area is confirmed as 1,400 square feet. Without recalculating everything, which way does the new point pull the relationship?

## Check your reasoning

Pine is now the smallest and most expensive home. With four homes the new averages are 1,625 square feet and 380. In hundreds of square feet the four products are +5 for Elm, −15 for Ash, zero for Oak and −90 for Pine. Their sum is −100. The sign has reversed. Investigate why area was missing before using three complete homes to represent the whole market.
