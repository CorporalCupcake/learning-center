From predictions to constrained decisions
# Why would you skip the most valuable call?

A ten-minute calling window forces a choice. The single most valuable call may use time that two shorter calls could share. How do we compare entire plans?

You have ten minutes. Calling Oak takes all ten and could save 90 minutes of later rework. Pine and Elm each need five minutes and could save 55 and 50 minutes respectively. Which calls do you make?

## List the feasible choices

Calling Oak alone gives 90. Calling Pine and Elm gives 105. Calling all three would need 20 minutes. Write o, p and e for the decisions about Oak, Pine and Elm. Use 1 for a call and 0 for skipping it. Multiply each choice by minutes saved to measure the benefit, and by call length to check the time limit.

`maximise 90o + 55p + 50e subject to 10o + 5p + 5e ≤ 10`

These yes-or-no choices make this a **binary optimisation** problem. The estimates supply values. A separate rule chooses a feasible combination.

## How fragile is that result?

Pine and Elm might report the same fault. If the second call duplicates 25 of the expected benefit, their combined value falls to 80. Oak wins. Adding the individual estimates assumed that calling one home left the other call’s expected benefit unchanged.

Cross a call off as soon as you include it. A calculation that fits the time limit by counting the same saving twice has found a high score for an impossible plan.

## Find the switching point

How much overlap would tie the plans? At what point would an extra five minutes help if the calls had no overlap?

## Check your reasoning

An overlap of 15 brings 105 down to 90. With 15 minutes and no overlap, Oak plus Pine earns 145. The extra five minutes are worth up to 40 here. A further five minutes adds Elm for 50, so the value of time is uneven.
