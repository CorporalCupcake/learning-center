# Where is the clue?

Suppose every number in a file survives but the order changes. A busy Saturday can turn into a quiet one and a window in a photograph can disappear. Which relationships must travel with the numbers?

Start with the photo. A reviewer wants to mark the glass in Oak’s skylight. Would a box around the window include the frame?

## What should we draw on the photo?

“Attic” labels the photo (**classification**). A box locates each skylight (**object detection**). Marking glass pixels individually (**segmentation**) lets you count just the glass pixels. To turn that count into square metres you would also need a scale and a way to account for the camera angle.

The model marks 80 pixels and the reviewer marks 100. They agree on 70. That leaves 80 − 70 = 10 marked only by the model and 100 − 70 = 30 marked only by the reviewer. Altogether, 70 + 10 + 30 = 110 distinct pixels were marked by at least one.

Divide the 70 shared pixels by those 110 to get about 64%. The shared region is the **intersection**. The whole region marked by either is the **union**. Their ratio, **intersection over union**, falls both for missing glass and for including too much frame.

## What if the clue is a sound?

A fan produces 100 cycles of sound each second. We call that 100 hertz (Hz). Measure the sound 100 times a second. Catching the same point each cycle makes it look constant. Different frequencies giving identical samples is **aliasing**. Increasing the sampling rate can reveal the oscillation.

Try 1,000 readings per second. That gives us 1,000 ÷ 100 = 10 readings per cycle. To distinguish frequencies below 400 Hz in an ideal band-limited signal, sample faster than twice 400, or 800 readings per second. Filter out higher frequencies before sampling so they cannot masquerade as lower ones. A **Fourier transform** separates frequencies. Repeat on short overlapping windows to see when the fan started.

## How busy will Saturday be?

From now on Oak means the viewing office serving the area around Oak Street. Its first four Saturdays had 18, 20, 22 and 24 visits. Predict 24 using last Saturday to capture the weekly pattern, or **seasonality**. After week five, compare the forecast with the actual count and use that count as the next guess. If the count is lower by four, next week’s guess falls by four too. This **rolling evaluation** uses only information available at each forecast deadline.

In a photograph we keep position, in a forecast we keep time and in a network we keep who is connected to whom. The first step in each problem is deciding which of those relationships the prediction needs.

## Which homes are actually close?

For a route between the Oak and Pine offices, the useful order is which streets connect. A river separates Oak and Pine. One route to the bridge and on to Pine takes 3 + 3 + 2 minutes. The other takes 4 + 5. The three-leg route wins by one minute. Junctions are **nodes** and streets are **edges** weighted by time. Together they form a **graph**.

Start at Oak with time zero. Treat every other travel time as unknown. Each junction with a known time sends neighbours its best time so far. They add street times and keep the smallest offer. After two rounds, routes up to two edges can contribute. Pine can receive the nine-minute route at that point. The eight-minute route is faster in real life but takes three rounds to reach Pine in our calculation. A round counts one connection, regardless of walking time. That’s **message passing**. A graph neural network learns how to combine messages, for example to predict foot traffic.
