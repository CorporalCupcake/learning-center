# Where is the clue?

Choose the output that answers the question, whether you’re looking at a photo, a sound, a booking history or a map.

## What should we draw on the photo?

**Classification** labels the whole photo “attic.” **Object detection** draws a box around each skylight. **Segmentation** labels individual pixels, so you can measure just the glass.

If the model marks 80 pixels and the reviewer marks 100, with 70 in common, the union contains `80 + 100 − 70 = 110`. **Intersection over union** is `70/110 ≈ 64%`.

## What if the clue is a sound?

Sample a 100 Hz fan hum exactly 100 times a second and you can catch the same point each cycle, making it look constant. At 1,000 samples per second you get ten samples per cycle. **Aliasing** occurs when different frequencies produce the same samples.

To capture a signal limited to frequencies below 400 Hz, sample above 800 Hz and filter out higher frequencies before sampling. A **Fourier transform** shows which frequencies are present. Short overlapping windows can show when the fan switched on.

## How busy will Saturday be?

The last three Saturdays had 18, 22 and 20 viewings. Start with last Saturday’s 20 as a baseline for the weekly **seasonality**. If this Saturday has 23, the error is three and next week’s guess is 23. That moving test is **rolling evaluation**. At each forecast date, use only what you knew at the intended lead time.

## Which homes are actually close?

Oak and Pine are across a river. Model the streets as a **graph** with junctions as nodes and walkable streets as edges weighted by minutes. A three-edge route of `3 + 3 + 2` is faster than a two-edge route of `4 + 5`.

Each junction can send its best known time to neighbors, who add the street’s time and keep the smallest offer. After two rounds, routes of up to two edges can reach a node. This is **message passing**. A graph neural network learns how to combine neighbors’ information for tasks such as predicting foot traffic.
