# Can I bring my dog to Oak Street?

Oak’s brochure says “Pets welcome.” The current lease requires written approval for dogs. Which passage should the assistant quote?

## How did we find the wrong answer?

Filter by building and lease version. Match names and unit numbers exactly. For varied wording, represent passages as number lists that put similar meanings close together. These **embeddings** can put “Dogs welcome” near “Dogs prohibited”. Check the actual rule.

## How does the assistant read the sentence?

“Dogs require written approval. It must come from the owner.” What does “it” mean? The model splits text into pieces called **tokens**. At “it”, the model can weight earlier pieces such as “approval” and mix their information. That’s **attention**.

Suppose two possible next pieces score 1,001 and 1,000. Only their difference matters. Subtract 1,001 from both so we can work with 0 and −1. Raising the number e (about 2.718) to these powers gives 1 and roughly 0.368. Dividing each by their total gives 73% and 27%. This is **softmax**. Equal scores would give 50% each. A 73% chance of selecting a word tells us nothing by itself about whether the lease allows dogs.

## Where should the answer come from?

Fetch section 4 before drafting. Quote the written-approval condition and cite the lease. Looking up evidence first is **retrieval-augmented generation**. If the clause stops mid-page, fetch the rest or explain what remains uncertain.

Test search and writing separately. Did search find section 4? Given section 4 directly, did the answer keep the condition?

## What if the buyer says yes?

Before booking a viewing, confirm the request, property and time. The calendar checks access and availability. Reuse the booking reference on a double tap so it returns the existing reservation.
