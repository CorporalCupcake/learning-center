# Where is the clue?

The reviewer wants the area of glass in Oak’s skylight. Would a box around the window include the frame?

## What should we draw on the photo?

“Attic” labels the photo (**classification**). A box locates each skylight (**object detection**). Marking glass pixels individually (**segmentation**) lets you measure just the glass.

The model marks 80 pixels, the reviewer 100. They share 70. Together they cover 80 + 100 − 70 = 110. The overlap score, **intersection over union**, is 70/110 ≈ 64%.

## What if the clue is a sound?

A fan produces 100 cycles of sound each second. We call that 100 hertz (Hz). Measure the sound 100 times a second. Catching the same point each cycle makes it look constant. Different frequencies giving identical samples is **aliasing**. At 1,000 samples a second you get ten per cycle.

For frequencies below 400 Hz, filter out higher ones and sample above 800 Hz. A **Fourier transform** separates frequencies. Repeat on short overlapping windows to see when the fan started.

## How busy will Saturday be?

The last three Saturdays had 18, 22 and 20 visits. Predict 20 using last Saturday to capture the weekly pattern, or **seasonality**. If 23 arrive, the miss is three and next week’s guess becomes 23. This **rolling evaluation** uses only information available at each forecast deadline.

## Which homes are actually close?

A river separates Oak and Pine. One route to the bridge and on to Pine takes 3 + 3 + 2 minutes. The other takes 4 + 5. The three-leg route wins by one minute. Junctions are **nodes** and streets are **edges** weighted by time. Together they form a **graph**.

Each junction sends neighbours its best time. They add street times and keep the smallest offer. After two rounds, routes up to two edges can contribute. That’s **message passing**. A graph neural network learns how to combine messages, for example to predict foot traffic.
