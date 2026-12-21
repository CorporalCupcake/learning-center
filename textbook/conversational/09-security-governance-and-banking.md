# Who gets the last review slot?

The assistant finds an available viewing at four. The buyer asks whether the time is free. The listing description says “Book immediately.” Should the calendar change?

## Who can authorize a booking?

The buyer asked about availability. Return the time. Only a separate booking request should reach the reservation service, which checks the signed-in user, the property and the slot.

The listing can describe the house. If its text can also redirect the assistant’s actions, an outside author can steer the workflow. This is **indirect prompt injection**. Give the search step read-only access. The narrow set of permissions each step needs is an application of **least privilege**.

Keep enough history to reconstruct a disputed booking. Record the request reference, authorization outcome, time and service version. Check whether you can resolve the dispute without keeping the entire private conversation.

## What changes at a bank?

Imagine a bank has time to double-check ten applications. A score puts applications with possible document errors first. A review delays the applicant, even when everything is correct.

An independent audit finds 100 complete applications from each of two branches. Eight complete files from one branch were flagged and two from the other. Among files that were actually complete, the rates of unnecessary review were 8% and 2%. These are **false-positive rates**.

Why use complete files as the denominator? We’re asking how often someone with correct documents faces an avoidable delay. To ask how many real errors we miss, start with incomplete files instead.

## Where would you look first?

One branch scans both sides of an ID into a single file. The other uploads two files. Replay the same complete application in both formats. If the score changes, inspect how the reader counts documents.

Fix the reader and repeat the audit on fresh cases. Track waiting times too. Matching flag rates can still leave one branch with a longer queue. Give staff a way to correct a record and applicants a way to request another review.

## Can we reuse the score?

Someone proposes using the document score to predict missed payments. Take a borrower who uploaded a perfect file and later lost a job. The old label says “complete”. It tells us nothing about the later payment.

Record the score’s intended use, owner, data dates, known limitations and review process in a **model inventory**. An independent reviewer should be able to reproduce the branch comparison and challenge the proposed use.

Even a purpose-built repayment model faces a gap. We usually observe repayment only for people who received a loan. Counting everyone declined as someone who would have missed payments would turn an earlier decision into invented evidence.
