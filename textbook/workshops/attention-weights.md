Attention by hand • Queries, keys, values, softmax, masking and multiple heads
# How does a word choose what to carry forward?

When one word takes information from its neighbours, two questions arise. How much weight does each neighbour get? What information does that neighbour supply? Follow the two sets of numbers separately.

Read “The attic has a window. It opens outward.” At the last word, we have clues about what opens. To isolate one calculation, let just two earlier words supply information, “attic” and “window”.

Give “window” three votes and “attic” one. That means we take three quarters of our information from the window and one quarter from the attic. What exactly are we taking three quarters of?

## Separate matching from the message

Imagine each word has two numbers to pass on. In this toy example, the first represents a clue about a room and the second a clue about something that opens.

| Word | Votes | Share | Message |
|---|---:|---:|---|
| attic | 1 | 0.25 | [8, 0] |
| window | 3 | 0.75 | [0, 4] |

Multiply each message by its share. The attic contributes [2, 0]. The window contributes [0, 3]. Adding gives **[2, 3]**. The result keeps something from both words.

The messages are called **values**. The shares are **attention weights**. I gave the two coordinates convenient meanings so we can follow the arithmetic. Real models learn many coordinates and individual ones rarely have such clean labels.

## Where did the three votes come from?

The word being processed produces a numerical request, its **query**. Each earlier word supplies a description to match against, its **key**. The model learns how to make queries, keys and values from the words’ current representations.

Use a one-number query of 1. Give the attic a key of 0 and the window a key of about 1.099. Multiplying the query by each key gives scores of 0 and 1.099. Why choose that peculiar number? Raising e to 1.099 gives about three. Raising e to zero gives one.

Divide those positive numbers by their sum to get the shares 0.25 and 0.75. This conversion is **softmax**. It works for negative scores too. Adding the same amount to both scores multiplies both vote counts by the same factor, leaving the shares unchanged.

With several coordinates, multiply matching entries and add them. In **scaled dot-product attention**, divide that score by the square root of the number of coordinates in each key before applying softmax. This helps keep larger vectors from producing extreme differences just because more terms were added. Our example used one coordinate, so that divisor was one.

## Could the word “it” see “outward”?

In a model trained to predict the next word from the prefix, the position at “it” can see the earlier attic and window. It cannot know the ending yet. A **causal mask** excludes later positions before computing the shares. The position at “outward” has a longer history and can use the new evidence.

A reader processing the entire sentence at once can instead draw on both sides. The allowed information depends on the task.

## Why have more than one set of weights?

One calculation might retrieve the object that opens. Another might pick up its location. Each **attention head** has its own learned projections. The model combines their outputs. Inspecting one large weight tells us which message was emphasized in that calculation. It cannot by itself explain the final answer.

## Change the strength of the match

Keep the messages fixed. The slider sets the number of window votes for every one attic vote. Predict the output at equal votes before moving it. At zero votes we explicitly exclude the window, just as a mask would. A finite softmax score alone always gives a positive share.

The weights tell us how to mix. The values supply the ingredients. Changing a value while keeping the weights fixed can change the result. Rewriting the same weights as percentages cannot.

## What if the message changes instead?

Keep three window votes and one attic vote. Change the window message from [0, 4] to [0, 8]. Do the shares change? What reaches the next layer?

## Check your reasoning

Equal votes produce [4, 2]. With the original three-to-one votes and the new message, the answer becomes [2, 6]. The shares stay fixed because only the value changed. In a real model, editing a word can change all three projections at once. Holding two of them fixed here lets us see what the third one does.
