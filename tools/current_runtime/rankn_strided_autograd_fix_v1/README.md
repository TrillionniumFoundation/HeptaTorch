# Native strided graph layout and Version successor 2398

This package derives one new HIA image from the exact frozen 2394 source. It fixes two observed compatibility gaps in opcode 60015. Tensor execution remains native HIA machine code; Python emits source, transports requests and reads evidence.

## Native changes

The first leaf-gradient binding now checks the leaf's gradient layout contract. Non-singleton gradient strides must match the leaf; a singleton gradient stride must be nonzero to allow direct reuse. When the first contribution fails that contract, native code allocates a compact gradient with the leaf's strides, copies the complete logical F32 contribution, and establishes Version 1. The original contribution becomes collectible only after the clone succeeds. Existing bound gradients retain the original accumulation path.

The pure AsStrided geometry backward path no longer rejects a shared Version change merely because the current counter differs from construction time. This path consumes stored geometry and the explicit seed; it does not read saved forward Tensor values. Other graph families' saved-value Version rules are unchanged. The finite seed, geometry, shape, ownership and scope checks remain in place.

Four authored HIA functions are added. The complete old contribution and backward functions remain as named aliases, two original function routes are replaced, and every other parent function stays byte-identical. Composition reconstructs all 7,477,254 original source bytes and checks every function and dependency. The successor has 2,398 functions.

## Actual qualification

The local run uses the official pinned CPU Torch 2.15.0+cpu reference, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The two new reference populations were fixed before native comparison. Original successes and errors were retained unchanged.

| Population | Native cases | Backward calls | Result |
| --- | ---: | ---: | --- |
| Original canonical direct-leaf population across ranks 5 through 64 | 2,088 | 8,352 | PASS, zero actual differences |
| Singleton leaf layout population at ranks 5 and 64 | 112 | 448 | PASS, zero actual differences |
| Detached-alias mutation before backward, ranks 5 and 64 | 60 | 240 | PASS, zero actual differences |

Each population also passed complete raw frame/Owner replay and two independent changed-evidence controls. The three populations executed 63,863 frames and recorded 93,436 complete Owner observations and 24,945 rollback frames. Pure readers consumed 65,314,006,464 logical Owner bytes. They do not launch HIA or Torch or compute expected Tensor values.

The unchanged 2394 image's eight layout mismatches and all 240 Version refusals remain separate OPEN diagnostic records. No original comparison predicate or actual reference row was changed to obtain the successor result.

The original 2088 `execute`, `execute_step`, ownership controls and `main` functions are byte-identical in the successor gate. Only image admission and the producer census are specialized through a complete source inverse. Its pure and negative producers run the complete unchanged original sources. The Version gate adds literal alias creation and fill requests and invokes the same original backward and ownership predicates.

## Exact image and build boundary

- Aggregate source: 7,488,149 bytes, SHA256 `99e4dcf62a115bd1fc757d97c4250f712562e8f523f0a11d7cdb93724412bb5d`.
- Native ELF: SHA256 `28239c489fee5664dc6d66b98a3b5a4641585228ca3787ede28e8fa8bb8aab95`.
- Two cold native builds: 43 compilation units and 136 products each; all corresponding products are identical.
- Final complete build reader: 357 bound files, 9 reports, 272 native products and 88 native processes, with complete source inverse regeneration.

The local build used `provided_exact_2394`. The default historical reconstruction route is implemented but is not claimed as locally executed by this qualification. Gates require both full source and ELF identities and the complete paired report, using `tests/rankn_strided_autograd_fix_build_v1/admission.py`.

## Entry points and remaining scope

The request layout and opcode 60015 actions from the parent protocol are unchanged. `tests/rankn_strided_autograd_fix_v1/native.py` runs all original 2088 cases; `replay.py` and `negative.py` apply the original complete readers. `targeted.py`, `targeted_replay.py` and `targeted_negative.py` select `--population layout112` or `--population version60` and require the corresponding complete actual reference directory. Every output directory must be new.

The implementation remains F32, direct contiguous leaf to a real graph view, ranks 5 through 64, at most 256 leaf elements and 4,096 view elements, with explicit contiguous finite F32 seeds. Chained differentiable views, intermediate retained gradients, ranks below 5, other dtypes, `create_graph` and arbitrary upstream graph integration remain outside this qualification.

Root-owned resource v4 separately passed four real canonical-path OOM rollbacks and identical-request recoveries. The new gradient-clone allocation path has a separate resource gate and must be assessed from its own result. This package does not transfer numerical qualification from older images and does not establish a complete PyTorch rewrite.
