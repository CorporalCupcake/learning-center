Units, vector length, distance and projection
# Why did a change of units change the nearest home?

Oak’s corrected area is 1,800 square feet. To estimate its price you can use one other sale. A almost matches the area and B matches the bedroom count. What decides which home is closer?

| Home | Area in square feet | Bedrooms | Change from Oak |
|---|---:|---:|---|
| Oak | 1,800 | 2 | Starting point |
| A | 1,810 | 4 | 10 more square feet and 2 extra bedrooms |
| B | 1,850 | 2 | 50 more square feet and the same bedrooms |

## Draw the changes

Put area on the horizontal axis and number of bedrooms on the vertical axis. Use equal spacing for one unit on either axis. Start at Oak on this grid. Move 10 across and 2 up to reach A. Move 50 across and 0 up to reach B. Draw the straight line from Oak to A. It closes a right triangle with sides 10 and 2. By Pythagoras its length is √(10² + 2²) = √104, about 10.2. B is 50 away on this grid. A wins.

The pair of movements is a **vector**. Its straight-line length is the **Euclidean norm**. We quietly assumed that one square foot and one bedroom deserve equal steps on the grid.

## Now count area in hundreds

The two movements become (0.1, 2) and (0.5, 0). Their lengths are about 2 and 0.5. B wins. No house changed.

Choose units based on what matters for the task, or estimate typical spreads from training homes and measure in those units. Check the result against actual later sales.

## How much of a change points along a direction?

In a scaled diagram, move three steps across and four up. A ruler pointing straight across records three. Turn it to point along the movement and it records five. This signed amount along a unit direction is a **projection**. To describe a direction alone, give its arrow length one. Divide (3, 4) by its length 5 to get (3/5, 4/5). The horizontal movement contributes 3 × 3/5 along that arrow. The vertical movement contributes 4 × 4/5. Adding gives 9/5 + 16/5 = 5. This is why the ruler has to start with a unit direction.

A unit conversion leaves every room in place. If the nearest home changes, the distance calculation has silently changed how much it values a difference in area relative to a bedroom. Make that choice explicit.

## Try a different ruler

The movement stays (3, 4). Predict the reading for a ruler pointing straight down, with direction (0, −1). What if the ruler vector has length two?

## Check your reasoning

The signed reading is 3 × 0 + 4 × (−1) = −4. Using (0, −2) produces a dot product of −8. Divide by the ruler’s length, two, to recover the signed distance.
