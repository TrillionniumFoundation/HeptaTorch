# Versioned binary64 Adam and AdamW construction

This component adds the explicit `HTOPT064` request envelope, version 1, and persisted optimizer scheme tags 257 (Adam) and 258 (AdamW). The eight configuration words retain their complete binary64 representations across public requests, Owner state cloning, parameter-group reallocation, group inventory, audit and release. The previous `HTORCH03` request bytes and its F32 option-carrier path remain available through complete original function bodies.

The current source contains 3730 functions, with 3691 original parent functions byte-identical, nine replaced entry/dispatch/audit functions and thirty new definitions. Nineteen complete forward/inverse derivations retain the original bodies. The unchanged compiler grammar, SSA slots, signatures and all original compiler, linker, unit, stack and image limits apply. Its parent is the complete 11900931-byte Adam-order source pinned at `3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc`.

Actual paired cold builds produced the same 13619200-byte native image, SHA-256 `ffb4ad29428e21a737e5bac009af102e4c14dc2c7207df82944ffa27c58d46a1`. All 68 source/object/link/image products compared byte-for-byte. The full candidate source is 11994678 bytes, SHA-256 `ede92c1273a4b0057b055f30d894da7cc21cd70eb13ea80084d059aba8a6bb25`.

The actual public test exercised both algorithms with every one of the 128 override masks: 256 construction/add-group/lifecycle cases, 32 invalid-default refusals, 23 valid numeric edge configurations, three invalid protocol versions, retained gradient zero/None/drop behavior, legacy creation and a legacy no-gradient step. All 9748 public frames completed; the real executable exited 0 with both EOFs and empty stderr. Expected configuration bits come from the frozen independent plan. Full requests and replies are retained.

Wide-configuration optimizer steps explicitly return unsupported status 4 before modifying state. Binary64 configuration arithmetic, beta powers, parameter updates and full fixed-reference training comparison remain unfinished. F64 parameter support is being developed separately. Persistence here is in the owned runtime state across requests; disk checkpoints and `state_dict` serialization are not supplied by this component. Original14, original35, and full PyTorch qualification remain open.

## Reproduce

Use Python in isolated/no-site mode and the unchanged HIA compiler/linker. Supply the complete pinned parent source and the `tools/current_runtime/adam_scalar64_payload_v1/source` directory from this repository:

```sh
python3 -I -S -B reproduce.py --parent /absolute/aggregate.hepta --payload /absolute/adam_scalar64_payload_v1/source --compiler /absolute/stack-module-compiler --linker /absolute/stack-linker-session --output /absolute/new-output
```

`reproduce.py` derives the whole source, runs the original grammar/SSA and complete-inverse checks, partitions under the original 32768 relocation capacity, performs two independent native builds, compares every product, then runs the frozen public constructor suite. Each subprocess has a 1200-second bound and complete stdout/stderr records. No Torch installation, Python numerical kernel, process-memory read or private Owner capture is used to execute the candidate.

Two original integration failures are retained: the first candidate lacked Owner-level new-envelope admission, and the second lacked the outer optimizer audit/family dispatch. The public test's first input encoder also supplied nonzero words in inactive override fields and was correctly refused; its corrected encoder zeros only inactive transmitted fields while preserving the same frozen expected plan.
