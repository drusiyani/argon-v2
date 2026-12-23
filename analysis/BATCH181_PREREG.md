# Batch 181 (main session, 23 Dec 2026 ~13:28 UTC) - a software check, no strategy test: does the live bot's code do what the simulator says?

b165 found the bot and the simulator counting the 8x cap differently (worth 3-11% of the promised money) by reading both codes side by side. This does it by machine: prop/rules.py's own reconcile, core_out, core_sync and
close_rules run minute by minute through every day of both private eras (Sep 2015-2020, 2021-26) against a fake broker (analysis/replay.py), fed with the same official trades as the simulator (variant: cap as the bot counts it,
three news windows). Step 1 sizes, equity set back to $5,000 every morning, the core at its weight.
They AGREE if, per rule and era: at least 98% of the official trades get the same decision (taken / not taken), the average result differs by at most 0.02R a ticket, no ticket is left open overnight, the core is there once at every
close; and the two daily results correlate at 0.99 or more. Anything else is a bug in one of the two and gets found and fixed before any other batch is believed.
Known and expected: a rule's own exit is one minute later live (the bot sees the bar finish first).
