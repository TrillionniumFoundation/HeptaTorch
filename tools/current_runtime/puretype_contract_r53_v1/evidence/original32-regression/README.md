# Original target-preservation regression after R53 registry activation

The unchanged 9,151-byte `tests/check_acceptance_negative.py` ran against the installed source-owned R53 registry and original acceptance checker in a fresh isolated copy. Actual job `1a2c1e631e7-49c7-16269` returned exit 0 without a timeout. All 32 original adversarial rows were rejected, and the original baseline and progress-ordering positives completed. The frozen 25 input files and all 26 isolated files remained byte-identical.

`FROZEN_CONTROL.json` contains the complete controller, request and launch. `ACTUAL_DELIVERY.json` retains the complete report, process, both child streams, unchanged test and original MCP responses, including the rejected read before the successful bounded read. `ROOT_WHOLE_REVIEW.json` records independent verification of complete byte identities and result joins.

This is the existing target-preservation suite. It does not execute the separate 32 SOURCE/cold binding controls or qualify any additional native schema, derivative declaration or subsystem. Default accounting remains PASS/HOLD.
