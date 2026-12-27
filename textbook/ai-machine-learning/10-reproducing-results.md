# Can you reproduce Friday’s result?

Give a second analyst Friday’s files and ask them to recover the same call list. Which facts have to match before a difference in the list tells you something about the model?

On Friday the model flagged Oak before Pine. On Monday a colleague reruns the code and gets Pine first. Both runs report the same model version. Where would you look?

## Replay one number

On Friday the listing said 1,500 square feet. The saved rule added $100 per square foot to $200,000. Its estimate was $350,000, leaving a $60,000 gap from the asking price.

On Monday the table says 1,800. The increase of 300 square feet adds 300 × $100 = $30,000 to the estimate, bringing it to $380,000. That still leaves a $30,000 gap, larger than Pine’s $20,000. The correction explains part of the difference. It cannot explain the reversal by itself.

## Compare intermediate results

Look at the amount just after the model runs and again before sorting. Monday’s program adds $30,000 for station access after the model has produced $380,000. That extra rule can change while the model version stays the same. The quote becomes $410,000. Now Oak’s gap is zero and Pine wins.

Save the source revision, transformed inputs, exact model, output and sorting rule together. A colleague should be able to rebuild the ordering from that record. This is **reproducibility**.

## Is Monday’s version better?

Use later sales that neither version saw during development. Reconstruct the same morning for both versions using only the facts then available. Record each home’s error under each rule. Subtract the two errors on that home before averaging across homes.

This **paired evaluation** prevents a model getting credit for an easier set of homes. If the real goal is finding data errors, also compare verified corrections at a fixed number of calls. A smaller price error need not improve that ranking.

First reproduce the inputs, score and decision. Then challenge the evaluation. A second analyst can reproduce a flawed comparison perfectly, so agreement is the start of the review.

## Try a boundary case

At 1,900 square feet with no station premium, Oak’s gap falls to $20,000. What decides the order now?

The scores tie. Choose a reproducible tie rule, such as the earlier listing time followed by listing ID. Test that reversing the input rows keeps the same winner.
