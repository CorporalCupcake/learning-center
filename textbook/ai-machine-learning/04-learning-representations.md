# Can a photo help us spot an attic?

So far we have given the model measurements such as area. A photograph gives us brightness at many positions. How could a model turn those readings into a useful clue about Oak’s attic?

Look for the edge of the skylight. Glass can be brighter than the roof beside it. A change from dark to light matters more here than the brightness of either surface alone.

## Start with three patches of light

Let 0 mean black and 1 mean white. Read three neighbouring pixels across the edge, `[0.1, 0.2, 0.9]`. Subtract left from right. You get 0.8. On a uniform wall the two outer readings are equal, so subtraction gives zero. Sliding the same weights `[−1, 0, 1]` across the photo finds the edge wherever it moves. That’s a **convolutional layer**.

## What happens at the other edge?

Reverse the patch. The score becomes −0.8. Keep positives and replace negatives with zero. This rule is **ReLU**. An opposite filter catches the reverse edge.

The bend at zero lets layers combine active edges into shapes. Without a nonlinear step, stacked linear layers collapse to one. The patterns passed on are the network’s **representation**.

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

## How do we know what it learned?

Try fitting eight verified photos. If that fails, check labels and updates. Test on unseen houses. Cover any photographer logo shared by attic photos. Does the score fall?

Hide patches and predict the original pixels. They supply their own labels, hence **self-supervised learning**. Then train on labelled attics and compare against training directly on those labels.
