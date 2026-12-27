Training examples, labels, predictions and generalisation
# What exactly did the computer learn?

Earlier we received a finished check and counted its mistakes. This time we’ll keep a set of checked listings and use the mistakes to choose the rule itself. Which part of that process deserves the word “learning”?

Return to the two listings as they appeared at nine, before either sale. Oak’s asking price is $60,000 away from the middle nearby sale. Pine’s is $20,000 away. You chose the bigger gap yourself. Suppose you want the computer to decide which listings deserve a call, even on days with more calls available.

## Let the old calls vote

Here are four other listings from the past. An agent checked every one. Count one mistake for a needless call and one for a missed error. We’re giving those two consequences equal weight for now.

| Gap in thousands | Was the listing wrong? |
|---:|:---|
| 5 | No |
| 15 | No |
| 25 | Yes |
| 45 | Yes |

Try a rule that calls at a gap of $10,000 or more. It calls the last three, including one correct listing. Try $20,000. Now both calls find errors and neither error is missed. Try $30,000. One error slips through.

You supplied the form of the rule. The computer can try settings and keep one with the fewest mistakes. Choosing the setting from examples is **training**. The resulting rule is a **model**. Its adjustable cutoff is a **parameter**.

The gap is an input, or **feature**. Each verified yes or no is a **label**. Learning from input and answer pairs is **supervised learning**. Machine learning is one way to build AI systems. A person can also write fixed rules without fitting anything.

## What happens tomorrow?

Apply the fitted $20,000 cutoff to Oak and Pine. Both qualify. Using the rule on new records is **inference**. Choosing who gets the last available call still needs a policy.

Suppose a new, perfectly correct designer home has a $50,000 gap. The model is wrong. Performance on fresh homes tells us about **generalisation**.

When the next listing arrives, its gap goes into the rule already chosen. We get a prediction immediately. Only after checking what was actually wrong can we use this example to evaluate or update the rule.

## Can the table tell us the right cutoff?

Would $21,000 work equally well on the four past listings? Predict what changes for Pine.

## Check your reasoning

Every cutoff above $15,000 and at most $25,000 gives the same four answers. $21,000 would skip Pine. Compare promising cutoffs on other verified listings and account for the cost of missed errors. Four perfect answers cannot settle either question.
