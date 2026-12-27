# Can I bring my dog to Oak Street?

A buyer wants to bring a dog to Oak Street. Before composing a sentence, we need the rule for this particular home. How could we get a fluent answer even when we picked the wrong rule?

Suppose Oak’s brochure says “Pets welcome.” The current lease requires written approval for dogs. The answer should preserve that condition. The brochure alone gives a buyer no reason to seek approval.

## How did we find the wrong answer?

Filter by building and lease version. Match names and unit numbers exactly. For varied wording, represent passages as number lists that put similar meanings close together. These **embeddings** can put “Dogs welcome” near “Dogs prohibited”. Check the actual rule.

## How does the assistant read the sentence?

“Dogs require written approval. It must come from the owner.” What does “it” mean? The model splits text into pieces called **tokens**. At “it”, the model can weight earlier pieces such as “approval” and mix their information. That’s **attention**.

## How does a score become a word choice?

After mixing the available information, the model assigns a score to each possible next piece. Imagine there are just two choices, with scores of 1,001 and 1,000. Scores can be negative or larger than one. We need two positive shares that add to one.

1. Subtract the largest score, 1,001, from both. We get 0 and −1. This keeps the difference of one while avoiding enormous numbers in the next step.
2. Raise the number e, about 2.718, to each power. A zero power gives 1. A power of −1 gives the reciprocal, 1 ÷ 2.718 ≈ 0.368.
3. Add the results to get 1.368. Divide each result by that total. The shares are 1 ÷ 1.368 ≈ 73% and 0.368 ÷ 1.368 ≈ 27%.

This conversion is **softmax**. Why was subtracting 1,001 safe? It divides both positive weights by the same factor. Like changing both vote counts from 30 and 10 to 3 and 1, it leaves the shares unchanged. Equal scores would give 50% each.

The 73% is a chance of selecting a piece of text if we sample from those shares. A buyer asking about permission still needs the lease.

## Where should the answer come from?

Fetch section 4 before drafting. Quote the written-approval condition and cite the lease. Looking up evidence first is **retrieval-augmented generation**. If the clause stops mid-page, fetch the rest or explain what remains uncertain.

Test search and writing separately. Did search find section 4? Given section 4 directly, did the answer keep the condition?

Trace a disputed answer backwards. Did the reply follow the selected text? Did that text include the exception? Was it the current document for Oak? Repair the earliest step that failed and rerun the same question.

## What if the buyer says yes?

A “yes” to the pet condition tells us nothing about whether the buyer wants a viewing. Before booking, confirm the request, property and time. The calendar checks access and availability. Reuse the booking reference on a double tap so it returns the existing reservation.
