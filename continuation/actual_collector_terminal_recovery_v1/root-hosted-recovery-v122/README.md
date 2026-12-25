# Root hosted recovery v122

This checkpoint follows immutable publication 80a31c80463134f173ba7b398af21d7c67a21979. Full PyTorch acceptance remains HOLD, 0/17 gates.

1. Whole-read the v109 bootstrap and this overlay; validate Git blob, byte count and SHA256 of every used input.
2. Install bootstrap helpers, then whole-read the dd7ee6 completed-job helper named by helper_restore_overrides and replace R309:JobCapture:HelperCode. This is required; the older bootstrap helper predates the latest-ledger reservation fix.
3. Restore the union of 99 closed job keys, 156 closed legacy runs, 115 fixed job specifications and 30 original captures before any Actions terminal access. Whole-read capture records from their pinned immutable source. An intent, a closed budget or a retained response never authorizes a second transport GET.
4. Fresh-read the live branch ref, commit and tree, and prove this checkpoint's ancestry. Do not reset a newer live head to the pre-checkpoint head. Preserve distinct source82 and client14 domains and every exact source identity.
5. All future capture mutations are serial. The finite static helper peer does not establish distributed CAS. Main F32 source export is actual source-only success; complete numerical/native/Torch qualification remains separate.
6. Do not repeat completed root entry replays or closed log/artifact acquisition. Continue the ordinary public isolated reader, actual native workloads, full source reconstruction and minimum 64-module composition listed in pending.
