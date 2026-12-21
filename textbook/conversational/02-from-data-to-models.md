# What are 300 extra square feet worth?

Two homes on the same street sold last month. The smaller one had 1,000 square feet and sold for $300,000. The larger one had 2,000 and sold for $400,000.

Oak’s listed size is halfway between them. If the price rises evenly with size, halfway between the prices sounds reasonable too. That gives us $350,000.

Now the agent confirms the attic counts. At 1,800 square feet, Oak is eight tenths of the way from the smaller home to the larger one. Give it eight tenths of the $100,000 difference. You get $380,000.

The asking price is still $410,000. The gap has fallen from $60,000 to $30,000. Oak still comes ahead of Pine’s $20,000 gap.

## Where did the $30,000 come from?

We spread $100,000 over 1,000 extra square feet. That’s $100 per square foot. Multiply by the extra 300 and you have the adjustment.

That $100 is the **slope**. It tells you how much the estimate changes for one more square foot. Write the same calculation for any size.

`estimate = $300,000 + $100 × (square feet − 1,000)`

You could measure size in hundreds of square feet instead. The slope becomes $10,000 per hundred. Oak still gets $380,000. The units were up to us. The assumption that each extra foot is worth the same amount deserves a closer look.

Would you use that rule for a 6,000-square-foot mansion? It gives $800,000. We’ve gone well beyond either sale. Extending a pattern outside the range we’ve seen is **extrapolation**.

## What if a third house spoils the line?

A 1,500-square-foot home sells for $380,000. Our line guessed $350,000. Draw the three sales on paper with size across the page and price up the side. The new dot sits $30,000 above the line. That vertical gap, actual minus predicted, is a **residual**.

Slide the whole line up $10,000. You now miss the two outside sales by $10,000 each and the middle one by $20,000. Did that help?

| Misses in thousands | Original | Shifted |
| --- | ---: | ---: |
| Small home | 0 | −10 |
| Middle home | 30 | 20 |
| Large home | 0 | −10 |
| Total distance | 30 | 40 |
| Sum of squares | 900 | 600 |

If every dollar of error costs the same, the original line wins. If one large miss is especially painful, squaring each miss before adding gives it more influence. The shifted line wins by that rule.

The number we ask the fitting process to make small is the **loss**. Choosing a straight line by minimizing the sum of squared misses is **least-squares linear regression**. We tried one shift by hand. A fitting routine can adjust both the height and the slope.

## What else might explain the middle sale?

Suppose the middle house is next to the station. You try adding $30,000 for a short walk to the platform. All three guesses now match exactly. How much evidence do you have for the station premium? One sale. A new kitchen could explain the entire difference.

Record size and station access for more homes. For Oak, 1,800 square feet and a short walk could be written as `[1800, 1]`, where 1 means nearby and 0 means farther away. Each input is a **feature**. The ordered row of numbers is a **vector**. Stack the rows and you have a **matrix**.

Our original line starts at $200,000 when size is zero. Add the two contributions to that starting value.

`$200,000 + 1,800 × $100 + 1 × $30,000 = $410,000`

The multiply-and-add part is a **dot product**. The starting value is the **intercept**. It positions the line. We’ve never seen a zero-square-foot house.

If the station premium holds up, Oak’s gap disappears and Pine moves to the front. How could we learn whether buyers of smaller homes pay a different premium?

## Could we ask a question instead?

Take four more sales, with prices in thousands.

| Size | Near station? | Price |
| ---: | :--- | ---: |
| 1,200 | No | 280 |
| 1,400 | Yes | 320 |
| 1,600 | No | 400 |
| 1,800 | Yes | 400 |

Cover the price column. You can ask one yes-or-no question before guessing. Which would you ask?

Ask about size first. At 1,500 square feet or below, guess the average of 280 and 320, which is 300. Above that, guess 400. You miss twice by 20. The squared misses add to 800.

Ask about the station first. The two distant homes average 340. The nearby pair average 360. The misses are 60, 40, 60 and 40 in magnitude. Their squares add to 10,400. Size wins.

Now ask about the station only in the smaller group. It separates 280 from 320 perfectly. In the larger group both answers already give 400. You’ve built a **decision tree**. Each question splits a group. Each final group, called a **leaf**, supplies a guess.

Why 1,500? Any cutoff between 1,400 and 1,600 would separate these sales equally well. A new home of 1,501 square feet exposes how much that arbitrary choice can matter.

## What if one sale changes the first question?

Draw four rows at random, putting each back after you draw it. You might see the same house twice and miss another entirely. Grow a tree on that sample. Repeat, giving each question a random subset of features to choose from.

Suppose three trees give Oak $300,000, $350,000 and $400,000. Their average is $350,000. That’s how a **random forest** combines its trees. Averaging can soften a jump caused by one unusual sale. If every tree reads the same incorrect floor area, they can all miss together.

There’s another way to give the second tree a job. Start every home at 350. On our four sales the remaining gaps are −70, −30, +50 and +50. The smaller pair need an average correction of −50. The larger pair need +50.

Apply a tenth of each correction. The guesses become 345 and 355. The next tree works on the gaps left over. This sequence of small corrections is **gradient boosting** for squared error. A tenth is a choice. Taking the full correction would get to 300 and 400 immediately, giving this particular sample more say in the first step.

We can keep adding questions until we know every sale by heart. To find out whether that helped, we need houses whose prices we’ve kept hidden.
