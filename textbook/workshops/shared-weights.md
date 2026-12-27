Backpropagation through two paths, shared weights and numerical gradient checks
# What if the same dial controls two calculations?

Two patches of one photograph contribute to a single score. Both use the same adjustable multiplier. If we turn it once, both contributions move. How should we combine those changes to bring the score towards 1?

The first patch reads 0.2. The second reads 0.6. Set the dial to 1. The readings add to 0.8, missing our target by −0.2. Squaring that miss gives a loss of 0.04.

## Which patch gets to change the dial?

Turn it from 1 to 1.01. The first patch goes from 0.2 to 0.202. The second goes from 0.6 to 0.606. Together the score rises by 0.008.

The second patch contributed three times as much because it was three times as bright. We need both contributions when we adjust the one dial. A parameter reused like this is a **shared weight**. Sliding the same small detector across an image reuses weights at many positions.

## Can we predict the effect without trying every dial?

Write the score as 0.2w + 0.6w, where w is the dial. The loss is the square of the difference between the score and 1.

At a score of 0.8, the local slope of the squared miss is 2 × (0.8 − 1) = −0.4. That tells us that nudging the score upward a little should help. Now trace each path backwards.

| Route to the score | Score change per unit of w | Contribution to the loss slope |
|---|---:|---:|
| First patch | 0.2 | −0.4 × 0.2 = −0.08 |
| Second patch | 0.6 | −0.4 × 0.6 = −0.24 |

Add the contributions. The loss slope for w is **−0.32**. We multiplied the local slopes along each path, then added the paths meeting at the same weight. That’s the part of **backpropagation** that a single chain of operations can leave mysterious.

## What does one training step buy us?

The slope is negative. Increasing the weight a little should lower the loss. Try subtracting a quarter of the slope from the starting weight. The new weight is 1 − 0.25 × (−0.32) = 1.08. The score becomes 0.864. The loss falls to 0.136² = 0.018496.

The quarter is the learning rate we chose. Use 2 instead and the weight becomes 1.64. The score reaches 1.312 and loss jumps to about 0.097. Knowing the downhill direction didn’t tell us how far to travel.

## Can we check the arithmetic independently?

Turn the dial a hundredth in each direction. At 1.01, the loss is 0.192² = 0.036864. At 0.99, it is 0.208² = 0.043264. Divide their difference by the total movement of 0.02 and you get −0.32 again.

This is a **finite-difference gradient check**. It gives us an independent way to check a few weights. Repeating two extra evaluations for every weight would get expensive on a large network.

Draw the two calculations meeting at the score and trace both back to the same multiplier. Two paths contribute to its adjustment, but there is only one stored number to update. Updating one copy per patch would define a different model.

## What if the second path subtracts instead?

Keep the same brightnesses and starting weight. The score is now 0.2w − 0.6w. The target stays at 1. Should training initially raise or lower w?

## Check your reasoning

The new score is −0.4 and the loss slope with respect to the score is 2 × (−1.4) = −2.8. The two path contributions are −0.56 and +1.68. They sum to +1.12. Subtracting a small positive multiple of that moves the weight down. This helps because the stronger path now subtracts from the score.
