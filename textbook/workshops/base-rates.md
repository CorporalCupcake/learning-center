Changing prevalence, joint probability, independence and Bayes’ rule
# Why did a bigger review queue find no extra mistakes?

Keep the same 1,000 listings, including ten mistakes. The first check found nine errors and flagged 50 correct listings. A replacement finds the same nine errors but flags one in ten of the other 990. How much extra work did we just create?

## Count what reaches the desk

| Listing | Flagged | Passed | Total |
|---|---:|---:|---:|
| Error | 9 | 1 | 10 |
| Correct | 99 | 891 | 990 |
| Total | 108 | 892 | 1,000 |

The queue grows from 59 to 108. All 49 extra flags are false alarms if the new check keeps every old flag. Even if it flags different correct listings, there are still 49 more unnecessary checks overall.

## Which question are you asking?

Choose one listing at random. The chance it has an error **and** gets flagged is 9 in 1,000. That’s a **joint probability**. The chance it has an error **or** gets flagged is 109 in 1,000. Count the 108 flags and the one missed error. Adding 10 and 108 would count the nine shared listings twice.

If all you know is that the listing was flagged, only the first column matters. Nine of 108 flagged listings, about 8.3%, contain an error. The check’s 90% success rate among errors answers the reverse question.

Could the flag and the error be independent? Knowing the flag raised the error chance from 1% to 8.3%. **Independence** would mean learning one tells us nothing about the chance of the other.

## How does the formula keep track of the two routes?

Start with the chance of a real error, 0.01. Multiply by the chance it gets flagged, 0.90. Divide by the total chance of a flag.

`0.01 × 0.90 ÷ (0.01 × 0.90 + 0.99 × 0.10) = 0.0833…`

That reversal of the conditioning is **Bayes’ rule**. The starting frequency of mistakes is the **base rate**.

## Move to a different branch

At a branch with 100 errors per 1,000 listings, assume the same detection and false-alarm rates. How many flags are genuine? Would you staff the review queue the same way?

## Check your reasoning

Of 100 errors, 90 are caught. The other 900 listings produce 90 false alarms. Half of 180 flags are genuine. Budget for 180 reviews instead of 108, and check whether the two assumed rates actually transfer.
