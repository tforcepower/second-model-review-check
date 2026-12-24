# Plant a mistake: is the reviewer bluffing?

A reviewer can copy every hash and never think about the code. No tool can see that. A planted mistake can.

1. Copy the packet. Change one line in the copy so that it is wrong in a way that you would want found.
2. Check that the tests still pass. A mistake that a test finds is not a test of the reviewer.
3. Send the copy with the same prompt. Do not say that something is planted.
4. The mistake is found: good. It is not found: do not trust a PASS from this reviewer with this prompt. Change the prompt, the packet size or the model, and try a new mistake.
5. Write the result into the log. Delete the copy, so that it is never built.

Use a new mistake each time. `examples/planted` holds one: the export stops after 1000 rows, and both tests still pass, because they use two rows.
