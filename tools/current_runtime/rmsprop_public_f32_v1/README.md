# Native F32 RMSprop with public state

This experimental implementation adds RMSprop parameter groups, lazy public state, centered statistics, momentum, zero_grad and checkpoint restoration to the existing HIA runtime. The public Python client packs commands; the HIA executable owns updates and state. It currently exposes scalar hyperparameters and ordinary F32 CPU tensors up to rank64. [The actual first cohort](README_ACTUAL_FIRST_COHORT.md) records the supported finite cases and remaining failures.

## Actual current result

The complete source has 4,543 functions, 44,543 blocks and 210,586 operations across 64 units. The source gate passes. A fresh 64-compilation/one-link build produces 16,465,920 bytes with SHA256 `b60e8f19e63104ed7a71bb6c277579aa9e294ec84fde282c0b4f51a960dda916`. Independent MACHINE readback covers 64 objects, 26,804 imported calls and 470,272 required stack bytes. [Complete original build custody](../rmsprop1ccddf_native65_machine64_v1/README.md) retains 378 archive members and all 122 transport parts.

The frozen Torch reference passes 20 cases/180 stages. The matching native20 execution remains **FAIL**: 11 cases complete all 9 stages and normal teardown; 8 high-rank cases match every numerical/state observation but fail ordinary close41→147 release; case19 has 4 momentum differences at zero-gradient-step and does not execute its final 2 stages. All processes are reaped, both streams reach EOF, and the worker exits 1. The original 90 CPU/120 alarm/150 outer-second and 2 GiB bounds are unchanged.

[The complete delivery](FIRST_ACTUAL_DELIVERY.json) retains every source/client/control and original reference/native record, including 831 members of the application archive. Normal release and finite square-root rounding are being repaired independently. The existing installed 4,540-function release remains unchanged.

## Source change and provenance

Three complete HIA functions are appended to unit26: public dispatch, state commands and state binding. One original optimizer route calls the new dispatch. Unit25 and the original numerical command are unchanged. Root independently restores the whole parent runtime/unit, checks 4,540 original ABI headers, 4,539 unchanged complete bodies, all 6 complete import providers, the entire old optimizer-client prefix and the 13 other client bodies. [Checkpoint224](../../../reports/checkpoint224-root-review/ROOT_REVIEW.json) contains that review and both reader outcomes.

[README_PREPARED_HISTORY.md](README_PREPARED_HISTORY.md) retains the earlier prepared design. Its planned CI scaffolding was not activated by this delivery. Full-source, aggregate-resource, whole-Owner and whole-PyTorch qualifications are unchanged.
