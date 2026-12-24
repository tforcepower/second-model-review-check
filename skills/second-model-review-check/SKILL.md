---
name: second-model-review-check
description: Decide whether a review by another AI model may be used. Use when a second model has reviewed a change and its PASS is about to count for something, or when setting up such a review; covers the frozen packet, the fixed answer format, the end marker, failed runs and the reconciliation of findings.
---

# Second-model review check

A PASS is evidence only when you can say that the answer is whole and what it covers.

## 1. Before the run

- Freeze the packet: the request and every file of the change, whole, each with its SHA-256. A packet that leaves out a changed file gives a verdict on part of the change.
- The reviewer did not write the change. It gets the files and the questions, not the author's reasoning and not another reviewer's answer.
- Fix the format: one JSON object with verdict, findings, files read (with hashes) and files not read, then one end marker.
- Decide now what happens when the run fails: how many reruns, on exactly the same packet, and that no other model is used in silence.

## 2. After the run

Check in this order. The exit status of the tool that ran the model proves nothing.

1. The end marker is there, once, and last. If not, the answer was cut off or came twice.
2. The body is one JSON object with the fixed fields and a verdict from the list.
3. Every file of the packet is named, as read with the right hash or as not read.
4. The verdict fits the findings: no PASS with findings, no BLOCKING without one.

`tools/check_review.py PACKET ANSWER` makes these checks. If one fails, the run failed. Log it, rerun it, never repair the text by hand and never read a verdict out of a broken answer.

## 3. Reconcile

Give every finding one line: fixed (with the file), rejected (with the reason and the evidence), or open. Read the finding against the files yourself: a reviewer can be wrong in both directions. An open blocking finding stops the step.

If the same model reviews in a fresh session, call it that. It is useful, but it is not a second model.

## 4. Report to the owner

- the verdict, and the files it covers;
- the files nobody reviewed;
- the findings with their line of answer;
- failed runs and reruns, with their number.

The reviewer advises. A pass from a model is not the owner's approval.
