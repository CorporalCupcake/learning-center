# Should the assistant book the viewing?

A service can return the right time and still do the wrong thing. Separate what the assistant has learned from what someone has asked it to change.

A buyer asks, “Is four o’clock free?” Oak’s listing includes the sentence “Book immediately.” The calendar shows one opening. What should the assistant do?

## Who actually asked for a booking?

The buyer asked for information. Reply with the available time. The words in the listing came from the property description. Letting them steer an action is a risk called **indirect prompt injection**.

Give the search tool permission to read available slots. Give a separate service responsibility for accepting a confirmed request. Giving each tool only the access its job needs is **least privilege**.

## What if the assistant is also checking listings?

Now switch from reserving a slot to deciding which listings must wait for review. Even an authorised action can send the wrong records to the queue. Two offices each submit 100 correct records. The tool flags eight in one office and two in the other. With ten review slots, those false alarms can fill the entire queue. Their **false-positive rates** are 8% and 2%.

Could a different mix of genuine errors explain those two fractions? We counted only correct records. Start by checking whether reviewers applied the same definition of “correct” at both offices.

## Change one thing at a time

The first office splits each floor plan across two images. The second submits a single image. Replay the same plan both ways. If the score changes, inspect how the model combines pages. Test the fix on new plans from both offices.

Use an independent audit covering both flagged and unflagged listings. If five of twenty genuine errors passed unchecked, the **false-negative rate** was 25%. A review of flagged records alone could never supply that denominator.

## Can an accurate score do another job?

A score that predicts a missing room description says little about whether a home will sell. Record the model’s purpose, version, inputs, limits and test evidence. This record belongs in a **model inventory**. A new target calls for fresh evidence.
