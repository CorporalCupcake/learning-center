# Can a photo help us spot an attic?

An Oak Street photo shows a skylight. Start with a detector for one edge.

## Start with three patches of light

Take three brightness values across the glass, `[0.1, 0.2, 0.9]`. Multiply by weights `[−1, 0, 1]` and add. The right-minus-left score is 0.8. A plain wall `[0.4, 0.4, 0.4]` scores zero. A **convolutional layer** slides the same weights across the image, so the response moves when the skylight moves.

## What happens at the other edge?

Reverse the patch and the score becomes −0.8. **ReLU** keeps positive scores and sets negatives to zero. Use a second filter with opposite signs for the reverse edge. The bend at zero lets layers combine active edges into shapes. Without a nonlinear step, stacked multiply-and-add layers reduce to one such layer. The patterns passed along are the network’s **representation**.

## Who chooses the weights?

**Backpropagation** computes how each weight affects the loss. An optimizer uses those gradients to update the weights. This PyTorch example takes a gradient for the first patch only.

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

The scores are about 0.8, 0 and 0. The last weight’s gradient is −0.36. Raising it slightly brings the first score closer to 1.

## How do we know what it learned?

First try fitting eight verified photos. If that fails, check the labels and updates. For the real test, hold out entire houses. If every attic photo shares a logo, cover it and see whether the score drops.

With unlabeled photos, try masking patches and training the model to reconstruct them. This is **self-supervised learning** because the original pixels provide the target. Fit an attic detector using labeled photos, then compare with direct training on those labels using the same unseen houses.
