# How much can two sales tell us?

Two homes sold for $300,000 and $400,000. You report $350,000 as the average. Then you notice both addresses are on the most expensive street in town.

Would another hundred sales from that street settle the question of what a typical home in town costs?

## Which homes did we get to see?

With more sales, one bidding war has less influence on the street average. You could get a very precise answer for that street while still consistently overestimating the town average.

Repeat the sampling process in your head. How much the answer moves from sample to sample describes its **variability**. How far its long-run average sits from the quantity you wanted is its **bias**. To learn about the town, sample across streets and account for how common each kind of home is.

## Which estimate came closer?

Set aside 100 later sales from across town. On the first home, the straight line misses by $40,000 and the forest misses by $25,000. The forest saved $15,000 in absolute error. On the next, it misses by $5,000 more than the line. Record −$5,000.

Why keep the two guesses together? A difficult home can make both look bad. Subtracting on the same home lets us see which handled that difficulty better. This is a **paired comparison**.

Suppose the average saving is $10,000. Individual savings typically scatter around that average by about $30,000, measured by their **standard deviation**. How much would the *average* move if we repeated the study?

## Why divide by ten?

For independent sales with the same variance, adding 100 differences multiplies their variance by 100. Taking a square root gives ten times the original spread. Dividing the total by 100 to get the average leaves one tenth of the spread.

That estimated spread of the average is its **standard error**.

`$30,000 / √100 = $3,000`

With enough independent observations for a normal approximation, take about two standard errors either side of $10,000. That gives roughly $4,000 to $16,000. A **95% confidence interval** built this way should cover the true average saving in about 95% of repeated studies under those assumptions.

Could the forest still do worse on Oak? Yes. We already saw a loss on the second home. Predicting a single result requires room for house-to-house variation too.

## What if 50 sales came from one building?

One renovation could change all 50 prices together. Counting them as 50 independent pieces of evidence can make the interval too narrow.

Try drawing whole buildings at random, allowing repeats, keeping each building’s sales together. Recompute the average saving each time. This is a **cluster bootstrap**. It needs enough independent buildings to represent how buildings differ. With only two buildings, the next useful step is to collect sales elsewhere.

Even a reliable $10,000 improvement in price error leaves our original question open. Did the agent use that one morning slot better?
