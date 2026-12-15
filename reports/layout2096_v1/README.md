# Native layout and typed-chain integration

The 2,096-function CPU candidate combines the exact recovered HIA2077
typed-view/autograd source with expand225 and repeat/tile226. All 38 HIA
translation units were freshly compiled into one executable.

| Gate on the same executable | Result | Protocol frames | Complete Owner observations |
| --- | --- | ---: | ---: |
| Expand fixed matrix and controls | 138 cases, 90 success and 48 domain refusal | 946 | 999 |
| Repeat/tile full analytic population | 2,004 cases, 1,488 success and 516 refusal | 13,014 | 14,484 |
| Cross-operation layout and raw Bool integration | 36 cases | 325 | 180 |
| Repeat protocol, AD, dimension and actual allocation controls | 210 protocol refusals, 26 AD refusals, six allocation failures and recoveries | 370 | 593 |
| Original typed-chain native regression | All 44 original children | 736 | 2,554 |
| **Actual native execution total** | **All five gates passed** | **15,391** | **18,810** |

The complete repeat population is not a sampled smoke run. It includes six
dtypes, ranks through 64, retained views, empty inputs, zero and negative
factors, and raw floating-point representations. The 36 integration cases
also preserve noncanonical Bool bytes in copied output.

The original typed-chain regression compares the unchanged original numerical
and Owner predicates with all fixed historical Torch reference observations.
Its 26 supported lifetimes and 14 controls passed. Four separately recorded
native domain refusals correspond to successful Torch observations; they are
not described as matching Torch errors. The gate checks 688 checkpoints and
46 rollback conditions. See the complete reader and transport fixture under
`tests/typed_chain2077_recovery_v1`.

`local-validation.json` binds all reports to source SHA256
`b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54`
and ELF SHA256
`d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4`.

The new layout tests used analytic expectations in this local environment.
The typed-chain fixture contains previously executed actual Torch observations;
no fresh Torch process was executed by these local runs. Separate pinned-wheel
CI collects and compares fresh Torch output. Source reconstruction, native
execution, historical reference comparison, fresh Torch comparison, and full
PyTorch acceptance retain separate outcomes.

Build from the exact parents using
`tools/current_runtime/layout_chain2096_v1/README.md`. The existing separate
2038 layout candidate now also has its complete 2,004-case repeat result and
a complete 117-file cold-build comparison recorded in
`reports/layout2038_v1`.

The default runtime and the repository-wide full-contract closure counters
are unchanged. These are finite CPU implementation and integration results.

## Subsequent complete source-toolchain rebuild

The compiler and 32 MiB input linker were subsequently rebuilt from pinned
Hepta commit `f33d8da316de8fdf27b504371f1a5310997ff548`. Both fresh tool bodies
match their fixed identities. Using those newly built tools, another complete
38-unit application build reproduced the source, every object, link request,
and final executable. The unchanged complete artifact reader compared all
120 files byte for byte and rejected shared artifact inodes.

`source-toolchain-rebuild.json` binds the full bootstrap, linker and cold-pair
receipts included here. This closes the earlier dependence on copied compiler
and linker binaries for reproduction. The bootstrap still uses a Python/GNU
ld host seed; full upstream toolchain qualification is a separate gate. The
comparison itself launches no application or Torch child, and the earlier
actual numerical reports keep their original execution facts.
