Debug training by trying to memorise a tiny batch
# What if a network cannot even learn eight photos?

A trained network misses attics in unfamiliar houses. Before asking why it struggles with new photos, can it learn the answers for eight photographs it has already seen?

Pick four clear attic photos and four plain rooms. Set aside the real evaluation set. Let the training program see the same eight photos repeatedly. A flexible network should be able to memorise these distinct, consistently labelled examples.

## Find the first broken link

1. Print the image IDs next to the answers. If an ID has opposite answers, no deterministic rule using the image alone can satisfy both.
2. Turn off random cropping for this check. Look at the actual pixels after preprocessing. A blank crop has lost the evidence.
3. Record a weight before and after a step. If its gradient is present but the weight never changes, inspect the learning rate and the list of weights the optimiser owns.
4. Compare a direct loss calculation on one row with the reported batch loss. Eight predictions paired with eight labels should produce eight losses. A mistaken array shape can pair every prediction with every label, producing 8 × 8 = 64 losses instead.

## Test the test

For four positives and four negatives, a system predicting 0.5 everywhere has average negative log likelihood of −ln(0.5), about 0.693. A confident wrong answer with probability 0.01 on the true class costs about 4.605 on that row. Inspect individual rows when the mean looks odd.

Learning the eight answers shows that the training path can change the output in the right direction. It says little about generalisation. Put the untouched photos back into the test only after the small check succeeds.

## Can we launch when training error reaches zero?

You restore random crops and add 200 new houses. Training remains perfect and performance drops to chance on new houses. Name two explanations and a test that distinguishes them.

## Check your reasoning

Review a fixed sample of new labels independently. Then compare results with and without crops on a frozen validation set of unseen homes. Incorrect labels and a crop that removes skylights demand different fixes. A tiny-batch test checks that the pipeline can learn at all. It cannot show that the learned rule travels.
