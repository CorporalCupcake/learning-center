# Can I bring my dog to Oak Street?

The brochure says “Pets welcome.” The current lease says dogs need written approval from the owner. How do we get the assistant to use the lease?

## How did we find the wrong answer?

Filter to the right building and lease version. Use exact matching for names and unit numbers. For varied wording, compare **embeddings**, numerical vectors that put related passages near each other. Both “Dogs welcome” and “Dogs prohibited” can score as similar to the question, so inspect the rule itself.

## How does the assistant read the sentence?

The model splits text into **tokens**, or pieces. In “Dogs require written approval. It must come from the owner,” **attention** lets the token “it” pull information from earlier tokens such as “approval.” Each position scores the information others offer and mixes it using those weights.

**Softmax** converts scores into probabilities. Suppose the only possible next tokens score 1,001 and 1,000. Subtract the maximum for numerical stability, exponentiate 0 and −1, and divide by their sum. The first gets about 73%. That measures the model’s next-token choice.

## Where should the answer come from?

**Retrieval-augmented generation** looks up evidence before drafting. Supply the lease’s section 4, keep the written-approval condition, and cite the clause. If the relevant paragraph is cut off, fetch the next page or explain what still needs verifying.

Test separately whether search retrieves section 4 and whether the answer preserves the condition when given section 4 directly.

## What if the buyer says yes?

Confirm the property and time and get a clear booking request. The calendar service checks permissions and availability. If the buyer taps twice, use the same booking reference so the second request returns the existing reservation.
