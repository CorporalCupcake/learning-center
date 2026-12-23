Bayes’ rule and changing prevalence
# A flag is usually right on errors. Is a flag usually an error?

Check 1,000 listings. Ten have a real mistake. The tool flags nine of those ten. It also flags one in ten of the other 990.

## Count what reaches the desk

The queue contains nine errors and 99 false alarms. Only 9 of 108 flagged listings, about 8.3%, contain an error. The tool’s 90% success rate among errors answers the reverse question.

Start with the chance of a real error, 0.01. Multiply by the chance it gets flagged, 0.90. Divide by the total chance of a flag.

`0.01 × 0.90 ÷ (0.01 × 0.90 + 0.99 × 0.10) = 0.0833…`

That reversal of the conditioning is **Bayes’ rule**. The starting frequency of mistakes is the **base rate**.

## Move to a different branch

At a branch with 100 errors per 1,000 listings, assume the same detection and false-alarm rates. How many flags are genuine? Would you staff the review queue the same way?

## Check your reasoning

Of 100 errors, 90 are caught. The other 900 listings produce 90 false alarms. Half of 180 flags are genuine. Budget for 180 reviews instead of 108, and check whether the two assumed rates actually transfer.
