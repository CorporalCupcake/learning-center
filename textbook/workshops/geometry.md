Units, vector length, distance and projection
# Why did a change of units change the nearest home?

Oak has 1,800 square feet and two bedrooms. Home A has 1,810 and four. Home B has 1,850 and two. Which one resembles Oak?

## Draw the changes

Start at Oak on a grid. Move 10 across and 2 up to reach A. Move 50 across and 0 up to reach B. The straight line to A has length √(10² + 2²), about 10.2. B is 50 away.

The pair of movements is a **vector**. Its straight-line length is the **Euclidean norm**. We quietly assumed that one square foot and one bedroom deserve equal steps on the grid.

## Now count area in hundreds

The two movements become (0.1, 2) and (0.5, 0). Their lengths are about 2 and 0.5. B wins. No house changed.

Choose units based on what matters for the task, or estimate typical spreads from training homes and measure in those units. Check the result against actual later sales.

## How much of a change points along a direction?

In a scaled diagram, move three steps across and four up. A ruler pointing straight across records three. Turn it to point along the movement and it records five. This signed amount along a unit direction is a **projection**. Multiply matching coordinates and add to compute it.

## Try a different ruler

The movement stays (3, 4). Predict the reading for a ruler pointing straight down, with direction (0, −1). What if the ruler vector has length two?

## Check your reasoning

The signed reading is 3 × 0 + 4 × (−1) = −4. Using (0, −2) produces a dot product of −8. Divide by the ruler’s length, two, to recover the signed distance.
