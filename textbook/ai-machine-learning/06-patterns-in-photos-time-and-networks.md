# Where is the clue?

Sometimes the order or position of measurements matters as much as their values. Shuffle the dates of a busy week and you lose which day to staff. Shuffle the pixels of a photo and you lose the shape of the window.

Start with the photo. A reviewer wants to mark the glass in Oak’s skylight. Would a box around the window include the frame?

## What should we draw on the photo?

“Attic” labels the photo (**classification**). A box locates each skylight (**object detection**). Marking glass pixels individually (**segmentation**) lets you count just the glass pixels. To turn that count into square metres you would also need a scale and a way to account for the camera angle.

The model marks 80 pixels, the reviewer 100. They share 70. Together they cover 80 + 100 − 70 = 110. The overlap score, **intersection over union**, is 70/110 ≈ 64%.

## What if the clue is a sound?

A fan produces 100 cycles of sound each second. We call that 100 hertz (Hz). Measure the sound 100 times a second. Catching the same point each cycle makes it look constant. Different frequencies giving identical samples is **aliasing**. At 1,000 samples a second you get ten per cycle.

For frequencies below 400 Hz, filter out higher ones and sample above 800 Hz. A **Fourier transform** separates frequencies. Repeat on short overlapping windows to see when the fan started.

## How busy will Saturday be?

From now on Oak means the viewing office serving the area around Oak Street. Its first four Saturdays had 18, 20, 22 and 24 visits. Predict 24 using last Saturday to capture the weekly pattern, or **seasonality**. After week five, compare the forecast with the actual count and use that count as the next guess. If the count is lower by four, next week’s guess falls by four too. This **rolling evaluation** uses only information available at each forecast deadline.

## Which homes are actually close?

For a route between the Oak and Pine offices, the useful order is which streets connect. A river separates Oak and Pine. One route to the bridge and on to Pine takes 3 + 3 + 2 minutes. The other takes 4 + 5. The three-leg route wins by one minute. Junctions are **nodes** and streets are **edges** weighted by time. Together they form a **graph**.

Start at Oak with time zero. Treat every other travel time as unknown. Each junction with a known time sends neighbours its best time so far. They add street times and keep the smallest offer. After two rounds, routes up to two edges can contribute. That’s **message passing**. A graph neural network learns how to combine messages, for example to predict foot traffic.
