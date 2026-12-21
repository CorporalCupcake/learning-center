# Where is the clue?

The photo tool says “attic”. The agent asks, “Which part of the photo made you think that?” A single word won’t tell her where to look.

## What should we draw on the photo?

Give a reviewer three tasks. First, label the whole image “attic”. Then draw a box around each skylight. Finally, color just the glass so we can estimate what fraction of the picture it occupies.

Those outputs define three different jobs. **Classification** assigns a category. **Object detection** locates individual objects. **Segmentation** assigns labels to pixels. A box includes the frame and possibly some ceiling, so counting every pixel in it would overstate the glass area.

Suppose the predicted glass covers 80 pixels, the reviewer marks 100 and they agree on 70. Together they mark 80 + 100 − 70 = 110 distinct pixels. Their overlap score is 70/110, about 64%. That’s **intersection over union**. Subtracting the shared 70 keeps us from counting it twice.

## What if the clue is a sound?

The agent records a humming fan during a viewing. Imagine its vibration repeats 100 times a second. Measure it exactly 100 times a second and you can hit the same point on every cycle. A steady hum can look like a constant number.

At 1,000 measurements per second, you see ten points per cycle. The number of measurements per second is the **sampling rate**. Different vibrations can leave identical samples at too low a rate. That ambiguity is **aliasing**.

For a signal limited to frequencies below 400 cycles per second, sample above 800 per second and filter out higher frequencies before sampling. A **Fourier transform** then tells you how strongly different frequencies appear. Use short overlapping windows if you need to locate the moment the fan switched on.

## How busy will Saturday be?

The agency logged 18, 22 and 20 viewings on the last three Saturdays. Yesterday, Friday, it logged six. Which days should guide staffing?

Try predicting 20, last Saturday’s count. If this Saturday brings 23, the miss is three. Move ahead a week and use 23 as the next guess. Repeating the test as you move through time is **rolling evaluation**. The repeating Saturday pattern is **seasonality**.

A week ahead, you may know that a holiday is coming. You won’t know Friday’s final bookings yet. Recreate that same lead time for every test.

## Which homes are actually close?

Oak and Pine sit 200 metres apart across a river. The nearest bridge adds two kilometres. Draw a dot for each junction and a line for each walkable street, with minutes written beside it.

This is a **graph**. Dots are nodes and connections are edges. If one route takes 4 + 5 minutes and another takes 3 + 3 + 2, the route with more edges is quicker.

Now imagine each junction passes its current best walking time from the station to its neighbors. Each neighbor adds the time along the connecting street and keeps the smallest offer. After two rounds, routes of up to two edges have had a chance to arrive. This exchange is **message passing**. A graph neural network can learn how to combine incoming information when the task is less clear-cut, such as predicting foot traffic.
