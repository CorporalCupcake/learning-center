# Can a photo help us spot an attic?

The earlier rule needed measurements someone supplied. A photo of Oak gives the computer only brightness values at positions. How could a repeated pattern of those values become evidence of an attic?

Look for the edge of the skylight. Glass can be brighter than the roof beside it. A change from dark to light matters more here than the brightness of either surface alone.

## Start with three patches of light

A pixel is one position in a grid of picture values. Here we use one number per pixel for brightness. Let 0 mean black and 1 mean white. Read three neighbouring pixels across the edge, `[0.1, 0.2, 0.9]`. Subtract the left reading from the right. The change is 0.9 − 0.1 = 0.8. We can do the same subtraction by multiplying each reading by a fixed weight and adding.

`(−1 × 0.1) + (0 × 0.2) + (1 × 0.9) = −0.1 + 0 + 0.9 = 0.8`

The zero weight says we chose to ignore the centre pixel in this check. On a uniform wall the two outer readings are equal, so subtraction gives zero. Sliding the same weights `[−1, 0, 1]` across the photo finds the edge wherever it moves. That’s a **convolutional layer**.

## What happens at the other edge?

Reverse the patch. The score becomes −0.8. Keep positives and replace negatives with zero. This rule is **ReLU**. An opposite filter catches the reverse edge.

The bend at zero lets layers combine active edges into shapes. Why introduce that bend? If one layer doubles a number and the next triples it, we could replace both with multiplication by six. If we first erase negative values, then 1 becomes 6 but −1 becomes 0. No single multiplier can do both. Without a nonlinear step, stacked linear layers collapse to one. The patterns passed on are the network’s **representation**.

## Who chooses the weights?

We want the first patch to score 1. Would increasing the last weight help? Use Python 3 with PyTorch installed. Each row in `patches` contains the three brightness readings for one patch. The `@` operation multiplies each row by the matching weights and adds. Predict all three scores after negative values are removed. Which row will influence the update if the loss uses only `scores[0]`?

```python
import torch

patches = torch.tensor([[0.1, 0.2, 0.9],
                        [0.4, 0.4, 0.4],
                        [0.9, 0.2, 0.1]])
weights = torch.tensor([-1., 0., 1.], requires_grad=True)
scores = torch.relu(patches @ weights)
loss = (scores[0] - 1).square()
loss.backward()
print(scores.detach(), weights.grad)
```

The first printed list contains about 0.8, 0 and 0. The second contains the loss slopes for the three weights, about −0.04, −0.08 and −0.36. The flag `requires_grad=True` lets PyTorch track how the weights enter the calculation. The call to `backward()` computes the slopes but leaves the weights unchanged.

Why is the last weight’s gradient −0.36? The first patch misses by −0.2. Squaring gives the loss a slope of 2 × (−0.2) = −0.4 with respect to the score. A change in the last weight is multiplied by that pixel’s brightness, 0.9. Multiply the two effects to get −0.36. Increasing the weight slightly helps. Only the first patch appears in the loss, so this step teaches the network nothing about the other two targets. Computing these gradients backwards is **backpropagation**. An optimiser uses them to update weights.

Trace one change in the photograph. It changes nearby readings, which change a pattern score and then the prediction. Training runs the reasoning back from a known mistake to the weights responsible. The next photo supplies new readings to those learned weights.

## How do we know what it learned?

Try fitting eight verified photos. If that fails, check labels and updates. Test on unseen houses. Cover any photographer logo shared by attic photos. Does the score fall?

Hide patches and predict the original pixels. They supply their own labels, hence **self-supervised learning**. Then train on labelled attics and compare against training directly on those labels.
