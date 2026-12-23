From predictions to constrained decisions
# Why would you skip the most valuable call?

You have ten minutes. Oak needs all ten and could save 90 in expected rework. Pine and Elm each need five and could save 55 and 50. Which calls do you make?

## List the feasible choices

Calling Oak alone gives 90. Calling Pine and Elm gives 105. Calling all three would need 20 minutes. Assign each home a switch that is 1 for a call and 0 otherwise.

`maximise 90o + 55p + 50e subject to 10o + 5p + 5e ≤ 10`

These yes-or-no choices make this a **binary optimisation** problem. The estimates supply values. A separate rule chooses a feasible combination.

## How fragile is that result?

Pine and Elm might report the same fault. If the second call duplicates 25 of the expected benefit, their combined value falls to 80. Oak wins. Adding the estimates assumed that the benefits were independent of the other choices in the plan.

## Find the switching point

How much overlap would tie the plans? At what point would an extra five minutes help if the calls had no overlap?

## Check your reasoning

An overlap of 15 brings 105 down to 90. With 15 minutes and no overlap, Oak plus Pine earns 145. The extra five minutes are worth up to 40 here. A further five minutes adds Elm for 50, so the value of time is uneven.
