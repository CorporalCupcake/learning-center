# Can a photo help us spot an attic?

Open Oak’s photo gallery. One shot shows a sloping ceiling, a skylight and a bed. You’d like the agent to see that shot first. How could a program pick it out?

## Start with three patches of light

Take three neighboring patches across the skylight. Rate their brightness from 0 to 1. Suppose you get `[0.1, 0.2, 0.9]`. Subtract the left value from the right. You get 0.8. On a plain wall with values `[0.4, 0.4, 0.4]`, you get zero.

You’ve made a little detector for a change from dark to light. Its weights are `[−1, 0, 1]`. Slide those same weights across the picture and record each answer in its original location. That repeated local calculation is what a **convolutional layer** does in an image network.

Move the skylight across the room and the strong response moves with it. We only had to choose three weights once.

## What happens at the other edge?

Reverse the first patch. Now the detector gives −0.8. If this detector’s job is to report only dark-to-light changes, keep positive answers and replace negative ones with zero. That rule is called **ReLU**. A second detector with the signs reversed can keep the other edge.

A later layer can look for two edges meeting at an angle. A later one still can combine shapes across more of the room. The patterns passed from one layer to the next are its **representation** of the image.

Why bother with the zeroing step? If every layer only multiplied and added, we could collapse them into one linear calculation with an offset. The bend at zero lets different patches activate different combinations of detectors.

## Who chooses the weights?

Show the network a confirmed attic. It gives the photo a 20% chance of showing one. We’d like changes that push that number up. Trace the error backwards, calculating how a small change in each weight would change the loss. That calculation is **backpropagation**. A separate update uses those slopes to move the weights.

Here’s the first detector in PyTorch. Each row is one patch. Watch what happens to the reversed patch.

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

The scores are about 0.8, 0 and 0. Only the first score enters this loss. The last weight has a slope of about −0.36 because the right patch is bright and the score is still below 1. Increasing that weight a little would help this example.

## How do we know what it learned?

Try fitting eight hand-checked images first. If the model can’t even memorize those, inspect the labels and updates. Then keep entire houses together when you set aside test photos. A second angle of the same bed makes a suspiciously easy test.

Suppose every attic image carries the same photographer’s logo. Cover the logo and score the photos again. A sharp drop gives you a reason to collect more varied examples.

If you have thousands of unlabeled photos, hide a patch and ask the network to reconstruct it. The original pixels supply the answer. This is **self-supervised learning**. You can then fit a small attic detector using the hand-checked labels. Compare it with a model trained directly on those labels using the same unseen homes.
