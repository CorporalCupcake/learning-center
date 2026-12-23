# Can a photo help us spot an attic?

Oak’s skylight has a bright edge. Could a computer find it even if the photographer moves?

## Start with three patches of light

Read three brightnesses across the glass, `[0.1, 0.2, 0.9]`. Subtract left from right. You get 0.8. A plain wall scores zero. Sliding the same weights `[−1, 0, 1]` across the photo finds the edge wherever it moves. That’s a **convolutional layer**.

## What happens at the other edge?

Reverse the patch. The score becomes −0.8. Keep positives and replace negatives with zero. This rule is **ReLU**. An opposite filter catches the reverse edge.

The bend at zero lets layers combine active edges into shapes. Without a nonlinear step, stacked linear layers collapse to one. The patterns passed on are the network’s **representation**.

## Who chooses the weights?

We want the first patch to score 1. Would increasing the last weight help? Ask PyTorch to trace the squared miss backwards to each weight.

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

The scores are about 0.8, 0 and 0. The last weight’s gradient is −0.36, so increasing it slightly helps. Computing these gradients backwards is **backpropagation**. An optimiser uses them to update weights.

## How do we know what it learned?

Try fitting eight verified photos. If that fails, check labels and updates. Test on unseen houses. Cover any photographer logo shared by attic photos. Does the score fall?

Hide patches and predict the original pixels. They supply their own labels, hence **self-supervised learning**. Then train on labelled attics and compare against training directly on those labels.
