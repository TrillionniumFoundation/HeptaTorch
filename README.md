# HeptaTorch

## Scalar protocol corrections

The canonical binding implements the pinned contracts for `Tensor.item()`,
`Tensor.__len__()`, `Tensor.__index__()`, `Tensor.__int__()`, `Tensor.__float__()`
and `Tensor.__complex__()`. The complex conversion matrix matches all 288
recorded protocol calls, and the original mixed-cast method passes its seven
equality and eleven exception assertions. Floating and complex conversion now
share one warning reservation and dispatch after the scalar body; a body error
remains the primary exception when warning dispatch also fails. Fourteen
constructible warning scenarios, four exception-metadata checks and the 109-case
floating regression pass. Integer conversion retains its 288-call evidence and
index conversion its 101-case evidence. Complete native streams, Owner
observations, earlier failures and per-method integration inverses are retained.
See [the scalar protocol record](docs/r46-scalar-protocol-progress.md) for
population boundaries, evidence and reproduction commands.

The global `set_warn_always` and `is_warn_always_enabled` APIs now control the
existing transpose and scalar warning sites. All 242 recorded candidate
observations match, including strict bool arguments, shared process state,
warning-as-error behavior and restoration of the default once state. The
484 original comparisons and all complete native/Owner replays are retained.

The literal factory now admits `complex64` and `complex128` inputs with
`requires_grad=True`. The exact 23-byte guard extension preserves the existing
native command97 encoding and all scalar/warning behavior. Five previously
blocked overflow/warning groups now pass all 20 observations, and seven separate
finite dtype groups pass another 26. Each complete native stream and Owner
observation is reproduced in a fresh process of the pinned `1d25bfc9...` image.
The [literal admission package](tools/current_runtime/ordinary_complex_grad_literal_static_r46_v1/README.md)
retains the baseline failure, fixed reference, full client inverse and executable
recorded-evidence check. This is distinct from command90 `requires_grad_` and
from the matching current96 client's SOURCE qualification.

## Current source assembly and cold build

The [current96 entry](tools/current_runtime/ordinary_hia_current96_entry_r46_v1/README.md)
assembles **82 source files and 14 matching client files from six pinned
packages**. The sixth [scalar, requires-grad and uint8 package](tools/current_runtime/ordinary_current96_scalar_requires_grad_uint8_static_r46_v1/README.md)
extends the fixed five-package SOURCE11 endpoint. Its HIA source contains
**4,415 functions in 64 typed units**, **44,808 blocks**, **210,156 instructions**
and **24,245 external calls**. Every final source and client byte is checked.

The matching endpoint incorporates the scalar protocols and warning state,
six-dtype `requires_grad_` state/error repair, and uint8 construction and
scalar/index conversion. The separate canonical overlay changes two files and
preserves the other twelve. Complete transformations are checked in both
original composition orders.

| Actual finite matching-client population | Result |
| --- | --- |
| Gradient state | requires-grad26, the complete original 919-byte method and two uint8 controls pass. |
| uint8 scalar/index conversion | All 52 inputs across eight observations match: 416/416. |
| Index and scalar truth | index101; truth149 in three forms and the original fifteen-clause method pass. |
| Warning control | All 242 observations and 484 comparisons match; seven complete math-pow methods retain 21 assertions. |
| Gradient-warning ordering | 71 separate observations and 27 backward calls pass. |
| Length and scalar protocols | Four original length methods/twelve assertions plus three scalar forms; integral96 and complex96 in three forms; float106 plus three error-first calls; and the complete original mixed-complex method pass. |

The separate canonical endpoint passes the 52-input/416-observation conversion
population and the 26-case gradient-state population with the full original
method and two uint8 controls. The explicit-release adapter correction and its
earlier failed Owner result are both retained.

A fresh **64-compiler plus one-linker build** produced the **16,445,440-byte**
image with SHA-256
`e3a90c3646de92b4b27627d6287452e1184cde053b02a7c9ff7e163a49cb7d6c`.
All 65 processes finished successfully without object reuse. The measured stack
path is **457,552 bytes**, with **461,648 bytes** required including reserve.
All fourteen original limits remain enforced.

The sixth package contains **491 files / 27,230,641 bytes**. Its independent
portable CLI actually completed under the original 1,200-second / 4-GiB
envelope. The complete declared six-stage entry also actually completed under
its 3,000-second / 4-GiB envelope: all six children returned zero with complete
streams and empty stderr, and all 96 final files matched exactly. These
offline commands reconstruct sources and replay existing execution records.

With CPython 3.12 or newer, assemble into a fresh directory:

```sh
python3 -I -B -S tools/current_runtime/ordinary_hia_current96_entry_r46_v1/assemble_current.py --output /tmp/heptatorch-current96
```

The Makefile provides `current96-source`, `current96-native` and
`current96-example`. The [build guide](docs/build.md) identifies the toolchain
and output directories. The source is written to `source82/` and its matching
frozen client to `client14/`. The original training-example result remains
[historical 5a506b0f-image evidence](validation/current96-example-r46/RESULT.json).

The fixed parent retains its completed **SOURCE11** and all 45 complete parent
inverses. The sixth endpoint's separate **SOURCE12** is pending in this
publication. The eleven-obligation record stays bound to the original
five-package endpoint. AdamW/small-sum and uint8-fill repairs are subsequent
independent increments.

Same-image cumulative qualification continues. The complete 3,918-case
population, all **17 full subsystem contracts**, **2,590 native declarations**
and **688 derivative declarations** retain their original requirements.
The [main application record](docs/r46-current96-scalar-requires-uint8-main-application.json),
[scalar record](docs/r46-scalar-protocol-progress.md) and
[earlier seven-increment status](docs/r46-seven-increment-progress.md) identify
the exact populations and historical results.

## Tensor.item scalar error contract

The [item v5 package](tools/current_runtime/ordinary_tensor_item_error_contract_static_r46_v1/README.md) contains the complete one-method fix and its actual finite validation. Non-singleton tensors now raise `RuntimeError` with the actual element count. The original session gate, single element-count observation, value read and scalar decoding are preserved.

On the same current96 native image, the frozen v4 client failed all four original error samples plus the separate empty-Tensor contract; v5 passed all five. Both versions retained eight positive calls, with sixteen original cross-backend scalar comparisons. Each actual run and its fresh replay checked all 83 wire frames and 28 complete Owner observations. The 407-file package includes an offline replay CLI and the exact complete fourteen-file client inverse.

The same complete method change is applied to the current `bindings/python/heptatorch/_tensor.py`, with an independent AST check and a whole-file inverse. The current binding and frozen v5 client remain distinct snapshots; the native observations above apply to the frozen v5 snapshot. [Validation scope and source progress](docs/r46-current96-source-and-item-progress.md).

## Current HIA implementation and published qualification

The latest published qualified candidate is `ee6cebe7`. The complete [AdamW source and recorded qualification package](tools/current_runtime/ordinary_f32_api_adamw_r46_v1/README.md) is in [11bfb775](https://github.com/TrillionniumFoundation/HeptaTorch/commit/11bfb7758544c9a160dd5c4a964018c593519e79): **74 files / 8,201,708 bytes**, 4,375 HIA functions across 64 units, complete 82-file source and 14-file client reconstruction.

The exact candidate passed the **original AdamW 124/124** and, separately, **all 3,918 checks in the original 19-group cumulative population**. Both populations were actually executed on this image and independently reviewed. Their counts are reported separately; they do not establish 4,042 unique full-contract obligations.

### Exact source, records and cold products

The native image is **16,773,120 bytes**, SHA-256 `ee6cebe7d85ef07fb9815dd44752a33933fd22f7309290d1f27b1ef0b8fca0af`, leaving **4,096 bytes** under the unchanged 16 MiB limit. All 65 cold products and the complete 24,021-relocation link request are verified. The original 14 hard limits, all original typed ABIs and owners, three current source/client inverses and the fixed parent's nine complete inverses remain enforced.

The Python client change is the original **934-byte AdamW append**. The native change fixes the bounded ordinary F32 scalar-sum route and shares six complete F32 forward bodies. All other 13 clients and the earlier optimizer source prefix are retained.

The public records contain all four original 124-case datasets, including the **0/124 baseline**, **122/124 intermediate candidate** and **124/124 qualified candidate**. The original comparer, numerical words, all eight Owner tables and byte-identical wire replays remain fixed. The content-addressed archive restores 10,855 logical files / 545,220,089 bytes from 3,630 unique blobs.

The separate original 3,918-case result has **3,848 ordinary Owner sessions, 168 bounded-message Owner audits, 3,890 fresh replays and 28 configuration-only checks**. This capsule includes its summaries and control/authority records. It does not duplicate those complete raw case trees. The complete central raw-record review is identified in the [current summary](docs/qualification/r46_current_native_snapshot_v1/ORDINARY_F32_API_PUBLIC_SUMMARY.json).

The earlier [3e37724f complete cumulative package](tools/current_runtime/ordinary_f32_api_conv_frac_adam_r46_v1/README.md) remains the fixed reconstruction parent at [35c164a7](https://github.com/TrillionniumFoundation/HeptaTorch/commit/35c164a75f5e97e9920a5a6d2776e875879300bc). Its own qualification and full evidence remain unchanged.

### Published capacity increments

| Isolated source candidate | Actual executable-section change | Actual image change | Source publication |
| --- | ---: | ---: | --- |
| Six NLL forward CFG bodies and ten dimensions calls, fixed 3e → six CFG → dimensions | -6,898 bytes | -8,192 bytes | [977b237e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/977b237ebe072b544614f653452167f5c0023452) |
| NLL Saved-tail, whole fixed 3e → Next23 → Saved-tail path | -4,458 bytes | -4,096 bytes | [5f3a6c9f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5f3a6c9f88aa8b8dbdd5bd9afc6b4c615484ea9e) |
| Bounded CFG: 23 screened bodies, eight changes | -1,415 bytes | 0 bytes | [f8fb6f70](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f8fb6f7035416c081594acfeba28bdc816ae8056) |
| Eight guarded F32 functions | -7,451 bytes | -8,192 bytes | [a69ae9ef](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a69ae9ef25dc4206e34065c487ee5dd88ce69f64) |
| Legacy rank-4 F32 pooling, against Conv pair parent | -2,524 bytes | -4,096 bytes | [405d8a3f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/405d8a3fac1789a16840ffc3b80d2ce6d41237ea) |
| Conv post-mode dead parameters, against Conv mode parent | -1,008 bytes | -4,096 bytes | [18015d50](https://github.com/TrillionniumFoundation/HeptaTorch/commit/18015d5058b74ae08197bc7f063b1dbf94bc62f2) |
| Dropout / IndexedAdd F32 control flow | -5,405 bytes | -4,096 bytes | [0ae14388](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0ae143882ffee4273681ec4418b7a794a5036055) |
| Conv private-mode liveness, against Conv pair parent | -812 bytes | 0 bytes | [a3f1c83e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a3f1c83ea5454708de6c0bf5b042b4accff192e6) |
| Conv pair F32 shared body, against ten-CFG parent | -19,337 bytes | -20,480 bytes | [b474a7e2](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b474a7e25de93e275db8304d9ee54d3be151b0b1) |
| Ten ordinary F32 transparent CFG bodies | -10,637 bytes | -8,192 bytes | [d7ea7892](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d7ea78927c1a4411b266be8e26e18f076791cf79) |
| BatchNorm F32 branches | -2,260 bytes | 0 bytes | [d6524c99](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d6524c99816b1a1fa8a3bf5614b6cd992ca412ad) |
| Gather and Concat F32 control flow | -6,220 bytes | -4,096 bytes | [8a37f71a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/8a37f71aec1f9f9d5c63ccc681d6cff193f9e46e) |
| Shrink shared forward body | -600 bytes | 0 bytes | [b2778abe](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b2778abe65d897480b05ce49ddb80193ba87c2d6) |
| Fourteen F32 forward functions | -11,746 bytes | -12,288 bytes | [4745384](https://github.com/TrillionniumFoundation/HeptaTorch/commit/474538439e74921eedf8d7ed5cc44b1c6b2d825e) |
| Linear F32 control flow | -778 bytes | 0 bytes | [687bcef](https://github.com/TrillionniumFoundation/HeptaTorch/commit/687bcefbde52d0ac02e2a48e5dc87f39fb7267e2) |
| Leaf bitmap and sequential control flow | -4,755 bytes | -4,096 bytes | [eb7d47b](https://github.com/TrillionniumFoundation/HeptaTorch/commit/eb7d47ba28f41edc0599e12f9d7f3c1264885301) |
| Closed F32 control flow | -140 bytes | 0 bytes | [b46e6a4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b46e6a4b9c4d89598da2cd32791f7a81ba3bac9e) |

The thirteen recent source capsules contain **732 files / 24,113,957 bytes**: [NLL forward dimensions](tools/current_runtime/ordinary_f32_nll_forward_dimensions_capacity_r46_v1/README.md), [NLL Saved-tail](tools/current_runtime/ordinary_f32_nll_saved_tail_capacity_r46_v1/README.md), [23 screened CFG bodies](tools/current_runtime/ordinary_f32_bounded_twenty_three_cfg_capacity_r46_v1/README.md), [eight guarded F32 functions](tools/current_runtime/ordinary_f32_guarded_eight_capacity_r46_v1/README.md), [legacy rank-4 F32 pooling](tools/current_runtime/ordinary_f32_capacity_legacy_pool_rank4_r46_v1/README.md), [Conv post-mode](tools/current_runtime/ordinary_f32_capacity_conv_post_mode_liveness_r46_v1/README.md), [Dropout/IndexedAdd](tools/current_runtime/ordinary_f32_capacity_dropout_indexedadd_cfg_r46_v1/README.md), [Conv mode](tools/current_runtime/ordinary_f32_capacity_conv_mode_liveness_r46_v1/README.md), [Conv pair](tools/current_runtime/ordinary_f32_capacity_conv_pair_r46_v1/README.md), [ten-function CFG](tools/current_runtime/ordinary_f32_capacity_transparent_cfg_r46_v1/README.md), [BatchNorm](tools/current_runtime/ordinary_f32_capacity_batchnorm_branch_r46_v1/README.md), [Gather/Concat](tools/current_runtime/ordinary_f32_capacity_gather_concat_r46_v1/README.md) and [Shrink](tools/current_runtime/ordinary_f32_capacity_unit16_shrink_r46_v1/README.md). Six-forward adds 61 files / 4,766,475 bytes, with its complete fixed 3e → six CFG → ten dimensions reconstruction, both 62-function scopes, 55 guard contracts, 15 original job records and two original failures. Its independent portable review also preserves the reviewer's initial syntax failure and correction. It has no runtime dependency on Next23. Saved-tail adds 40 files / 1,978,378 bytes and retains the complete fixed 3e → Next23 → Saved-tail reconstruction, three-mode typed effect proofs, original 17 job authorities and seven recorded failures. Its independent source/cold and portable reviews passed. Next23 adds 209 files / 3,009,250 bytes; its complete source/cold and independent portable reviews passed. It preserves all 23 effect records, both 55-function scope closures, 16 original job authorities and five original failures. Guarded8 adds 83 files / 1,916,559 bytes; Legacy Pool adds 29 files / 503,826 bytes. Their complete source/cold and independent portable reviews passed. Conv post-mode adds 36 files / 1,553,846 bytes and retains the full Mode → Conv pair → ten-CFG → fixed ancestor reconstruction. Dropout/IndexedAdd publishes all 35 files / 5,738,896 bytes, including the complete two-parent scope, six effect-proof stages and all public/private projection inverses. Every capsule restores all 82 current source files, 14 clients and complete parent inverses. Their fixed reconstruction ancestor contains 144 members, 2,113 restored files and nine complete inverses. The public default entry verifies source; the explicit cold option verifies all 65 products and the full ordered link request.

The ten-body transformation removes 21 instructionless forwarding blocks and shares 24 alpha-equivalent terminal blocks, with all ten original F32 prefixes covered for arbitrary zero and nonzero guard results. BatchNorm retains all 79 original operations and changes only seven terminators while removing four empty blocks. Gather/Concat includes six complete transformation stages and exact inverses, including the original inventory-count correction from 740 to 739. All source-reader, measurement and preparation failures retain their original identities and explicit corrections.

These independent source/cold results do not inherit the parent's 3,918 behavior checks. Fourteen-forward explicitly replaces six-forward. Independent code and page reductions are recorded against their own fixed parents and are not added as a combined-image result. The two rejected Pool configuration candidates, whose executable sections increased by 8,806 and 2,822 bytes, remain in the audit record.

The published **Conv pair** candidate shares two F32-gated original entry bodies through one private helper, preserving both original prefixes and fixed mode-0/mode-1 callers. Against the exact ten-CFG parent, it measured **-19,337 text bytes / -20,480 image bytes**; its **16,748,544-byte** image leaves **28,672 bytes**. All other 63 object files remain byte-identical. Complete source/cold review, independent publication review and all whole-file restoration checks passed before publication. Its numerical behavior qualification remains open.

The published **Conv private-mode liveness** candidate removes ten dead block parameters and 29 dead edge arguments from the existing private helper. All 36 original blocks, operations, branch conditions, typed signatures and both fixed F32 callers are preserved. Against its exact Conv pair parent, the actual cold build measures **-812 executable-section bytes / 0 image-byte change**; all other 63 objects remain identical and image headroom remains **28,672 bytes**. Complete source/cold and portable-package reviews passed, including the public fixed-point replay and whole ancestor reconstruction. Numerical behavior qualification remains open.

### NaN/PReLU and normalization composition

The self-guarded F32 NaN/PReLU output-loop package is published in [d684d8f8](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d684d8f8a40588795e308f4c19846c600f5d9437): **405 files / 32,942,361 bytes**. [Portable source and local replay](tools/current_runtime/ordinary_f32_nan_prelu_static_r46_v1/README.md) retain the complete HIA transformation, original proofs, 368 source metadata records and original failure history. Independent and root review verified every public file's complete raw bytes and Git identity. The fixed replay covers 16 cutpoints, 16 helper blocks, the original prefix and weight-rank partitions and all 14 self-guard partitions. Its pinned workflow is [3dca423d](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3dca423d42d1631bdcd2ede3368c53c8a6cc3f88); [the first hosted run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51803245281) passed. All six steps succeeded; the complete 26,676-byte job log reproduces the exact 4,070-byte local report, and its uploaded artifact identity agrees with GitHub metadata.

The private seal's original metadata defect is retained alongside an independently checked, single-field erratum. Both complete I/O substitutions were reconstructed from the original code; the public package and original proof bytes are unchanged.

The **AvgPool rank-word HIA increment is published** in [bc755d9f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/bc755d9f149387afbf346a3966891222075b371c): **41 files / 3,050,875 bytes**. [Complete owner19 sources and local replay](tools/current_runtime/ordinary_f32_avgpool_rank_word_static_r46_v1/README.md) retain five exact helper substitutions, all 43 typed blocks, ordered opaque effects, whole inverses and both measured ELF objects. The local replay passes; actual standalone executable sections decrease **380 bytes**, while the object grows **32 bytes**, with 787 external relocations unchanged. The pinned workflow is [47ecadc1](https://github.com/TrillionniumFoundation/HeptaTorch/commit/47ecadc1f5e1fdd4ee4a2f39976421da89673378); [run 51818446120](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51818446120) passed all six steps. Its complete 23,148-byte log reproduces the original 5,732-byte report hash. At that publication, ten portable static packages contained **2,630 files / 167,117,524 bytes**. The combined image has not been remeasured.

The **BatchNorm terminal-parameter increment** is published in [26bf7f1f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/26bf7f1f0dc89b5cc66c70f759e1295e72627334): **36 files / 1,877,710 bytes**. [Its complete local replay](tools/current_runtime/ordinary_f32_batchnorm_dead_params_static_r46_v1/README.md) preserves both original contexts, all operations and four exact incoming edges while removing three unused block parameters. The historical cold-context measurement reduces executable sections by **235 bytes** and the object by **240 bytes**. Of 104 symbols, 52 machine-code hashes change and only batchnorm_eval changes size; 103 other source bodies remain exact. The current shared context has static proof only. [CI 51819101617](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51819101617) passed all six steps. Its complete 21,641-byte log reproduces the original 54,524-byte report hash.

The **Shrink existing-delta increment** is published in [5cf9cd27](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5cf9cd271f5f23220aa88d9a2b4ea27b35894e3d): **65 files / 1,256,593 bytes**. [The complete local replay](tools/current_runtime/ordinary_f32_shrink_delta_static_r46_v1/README.md) passes an existing wrap subtraction through the original edge, removes two duplicate pure operations and stays at 14 of 16 allowed block parameters. All 21 calls, ordered effects, fourteen scope bodies and the complete owner16 inverse are retained. Both executable sections and the object decrease **24 bytes**. The original packaging failure and exact AST-extraction repair remain recorded. [CI 51821077755](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51821077755) passed all six steps; its complete 20,600-byte log has been verified.

The **weighted NLL nine-site increment is published** in [db53db0d](https://github.com/TrillionniumFoundation/HeptaTorch/commit/db53db0d883da46502bade415abcf19c009cdfb6): **65 files / 2,178,662 bytes**. [Complete owner19 source and local replay](tools/current_runtime/ordinary_f32_weighted_nll_dimensions_static_r46_v1/README.md) reuse an existing helper and preserve all 22 blocks, 45 ordered reads in the changed regions and 76 opaque events. The declared CLI actually passed, reproducing the package's 7,821-byte report. Its recorded two-object compilation reduces executable sections **4,745 bytes** and object size **4,960 bytes**, with external relocations changing from 787 to 778. Both complete owner19 inputs, the exact transformation and effect proof, original caller scope, measurement-control inverses and recorded objects are included. Four packaging failures remain recorded. [CI 51823398093](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51823398093), published in [5d416a1b](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5d416a1bf9f91268027260a3276a03c2c114e72c), passed all six steps. The complete 20,741-byte hosted log reproduces the original 7,821-byte report hash.

The **remaining three-site NLL increment is published** in [9218a79e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9218a79e8759bfcf6ae8a77e8e13e66a90231582): **53 files / 2,054,939 bytes**. [Its local replay](tools/current_runtime/ordinary_f32_nll_remaining_dimensions_static_r46_v1/README.md) reproduces the original 95,590-byte effect proof and complete two-function/owner19 inverses, preserving all 11 blocks, 40 ordered opaque or checked events and the two independent offset-96 reads. The CLI passed and produced the recorded 1,744-byte report. Six original process histories, including two failures, and the complete measurement-control inverses are retained. Actual isolated compilation reduces executable sections **1,299 bytes** and object size **1,368 bytes**, with relocations 772→769. The public runner verifies the historical records; it does not recompile or reconstruct object binaries. [CI 51824323981](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51824323981), published in [bb40264e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/bb40264ee8bf02a7c630911f3b564427a5ad5b3b), passed all six steps. The complete 20,755-byte hosted log reproduces the original 1,744-byte report hash.

AvgPool, BatchNorm and Shrink form the preserved three-increment intermediate, followed by weighted NLL and remaining NLL as the fourth and fifth stages. The frozen fifth remains **4,403 functions / 24,116 external calls**. The explicit sixth stage changes weighted NLL admission and the seventh reuses nine same-block constants. Both later static states have **4,403 functions / 24,115 external calls**, with **4,629 instructions** in the seventh owner19. Root reconstructed both full owner transitions and checked unchanged other 79 source pins and all 14 clients. The **single seven-stage source task completed with exit 0**, producing **4,403 functions / 24,115 external calls / 64 units / 82 source files / 14 clients** with complete durable **17,449-byte stdout / empty stderr**. All 49 original parent functions and all original source admission and transformation proofs are preserved. The original terminal collector failed on the report field `bound_source_request` versus the actual `bound_request`; that failure remains recorded. After the exact field and dependent-pin repair, the actual collector, independent completion review and cold-request resolver each completed with full exit 0. The completion review retained all **41 complete source/client inverse records**. That corrected cold task was later explicitly cancelled during the same uncached source readmission, with complete exit -15 and no timeout. Its 64-compiler/one-linker plan, all 14 limits, 14,400-second outer budget without MemoryMax and 330-second child-build budgets remain unchanged; no automatic rerun is inferred. No new seven-stage native image or behavior result has been claimed.

The **weighted NLL admission-function increment is published** in [38cfc326](https://github.com/TrillionniumFoundation/HeptaTorch/commit/38cfc3268cf8116ee6b44a5cbef4c609f3d078e7): **51 files / 2,893,102 bytes**. [Its local replay](tools/current_runtime/ordinary_f32_weighted_nll_admit_static_r46_v1/README.md) preserves all eight blocks and 15 ordered opaque events, verifies complete owner/function inverses and reconstructs both archived ELF objects. The actual declared CLI passed with a 6,384-byte report and independently recomputed executable sections **−416 bytes**, object size **−440 bytes**, and relocations 772→771. [CI 51826391045](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51826391045), published in [9dd4222a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9dd4222ac84ff1fca4f0b2dd82ce653147aca5a1), passed all six steps; its complete 20,674-byte log reproduces the original 6,384-byte report hash. Its explicit sixth-stage static combination is complete and remains separate from the frozen fifth-stage entry.

The **NLL local-constant package is published** in [1c866a5e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1c866a5eb48e96f54eb52b8667c2650ff1916b5f): **47 files / 3,291,716 bytes**. [The declared local replay](tools/current_runtime/ordinary_f32_nll_local_constants_static_r46_v1/README.md) actually passed, preserving **23 blocks, 49 opaque/checked events, 89 helper-expanded events**, both independent offset-96 reads and complete function/owner inverses. It checks all **6 controller / 20 request / 3 launch / 51 contract** changes and independently reconstructs both recorded objects: executable sections **453,080→452,927 bytes (−153)**, objects **560,960→560,808 bytes (−152)**, relocations **760→760**. [CI 51830615743](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51830615743), published in [26e282f1](https://github.com/TrillionniumFoundation/HeptaTorch/commit/26e282f14419f58199969c2b3cbbbc3adc2a788a), passed all six steps; its complete 20,689-byte log reproduces the original 5,678-byte report hash. These measurements use the frozen fifth-stage baseline and establish no combined-image gain.

The **NLL cascade-predicate package is published** in [480686fa](https://github.com/TrillionniumFoundation/HeptaTorch/commit/480686fa2521ddeffecb0f190cf328ea2a8acb4d): **50 files / 3,448,963 bytes**. [Its declared replay](tools/current_runtime/ordinary_f32_nll_cascade_predicate_static_r46_v1/README.md) actually passed with the **12,870-byte report**, preserving 23 typed blocks, 49 ordered opaque/checked events, 89 helper-expanded events and both independent offset-96 reads. Seven calls use a new five-instruction helper; expanding those calls restores the ten original static dimension-read positions. The complete **9 controller / 21 request / 3 launch / 64 contract** inverses and both recorded objects are checked. Actual compilation on the frozen seventh-stage owner19 measured executable sections **452,511→452,140 bytes (−371)** and target-plus-helper code **17,927→17,556 (−371)**; complete objects **grow from 560,368 to 560,416 bytes (+48)**, with relocations **759→759**. [CI 51834483501](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51834483501), published in [f4c38aac](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f4c38aac40078675199ba86b9cc6515a9c8579c7), passed all six steps; its complete 20,713-byte log reproduces the original 12,870-byte report hash. A linked-image result is still required.

The **ordinary F32 multi-axis mean implementation is published** in [51aa9827](https://github.com/TrillionniumFoundation/HeptaTorch/commit/51aa98279e912d09d44480c83b9a03df8960167a): **110 files / 8,594,280 bytes**. [The complete source and declared local replay](tools/current_runtime/ordinary_f32_multiaxis_mean_static_r46_v1/README.md) preserve the original transform, verifier, parser, two complete owner inverses, all 14 actual client files, four recorded compiler objects and original adapter failures. The independently executed isolated CLI completed with exit zero and reproduced the entire **112,518-byte report**. The feature accepts tuple/list dimensions on ordinary F32 tensors of rank 0 through 4, at most 262,144 elements, each axis extent at most 262,144, successful admission by the original `sd_plan`, and requires_grad=False; it retains existing single-axis and omitted-dimension paths. The original public handle, sum plan and F32 divide path are preserved. Owner22 reaches its existing **256-signature limit**.

The **multi-axis mean gradient-composition package is published** in [31ed23ca](https://github.com/TrillionniumFoundation/HeptaTorch/commit/31ed23cab9fc51d005dc4fe54b6e8edfb01d2a09): **225 files / 16,375,083 bytes**. [Complete HIA source and local replay](tools/current_runtime/ordinary_f32_multiaxis_mean_grad_static_r46_v1/README.md) preserve the original 21 no-grad blocks and add ten gradient blocks using the real **Div → Sum** graph. Owner22 stays at its original 256 signatures; owner27 imports five existing functions. The declared isolated CLI reproduced the entire **47,990-byte report**. Two actual owner27 compiles measured executable sections **755,667→759,336 bytes (+3,669)** and objects **867,328→873,312 (+5,984)**, with relocations **876→882**. Root checked all 225 full files, both complete source/client inverses and all three recorded ELF files. [CI 51848796906](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51848796906), published in [1786bfc9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/1786bfc9b072a8549a04007ede9bed16bd4a4459), is queued. Native numerical/gradient behavior and actual `MeanBackward` / `next_functions` identity remain open.

The original PyTorch **`TestCommon.test_variant_consistency_eager` mean-gradient entry** is published in [0b356442](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0b3564423a64ec3c981b3b4ed39bc125226e1df1): **26 files / 297,405 bytes**, with [complete entry and binding instructions](tests/f32_mean_original_gradient/README.md). All five implementation files, both Owner files, the complete original method body, sample generators, seed and original tolerance rules are preserved. Its **20 original sample specifications** require **60 mean calls, 40 backwards, 40 original assertions and 40 gradient resets**; **180 additional cross-backend comparisons** remain separately counted. The new binder requires actual source, cold, native-image, client and pinned reference-Python inputs before creating a request. Static preparation checked 16 Python AST members and six zero-I/O missing-binding failures. Root verified every full public file and Git blob, including the complete reversals for the three metadata projections. These are entry-preparation checks; the original test has no native numerical execution result yet.

The **genuine native Mean node, conditional ownership lifetime and SSA repair are now published** in [86d378d7](https://github.com/TrillionniumFoundation/HeptaTorch/commit/86d378d76cc7a6b48c280b65b2e9c75bbc6e99ee): [183 physical files / 63,125,141 bytes](tools/current_runtime/ordinary_f32_multiaxis_real_mean_node_static_r46_v1/README.md). Storage-v3 reconstructs all **168 original logical files / 62,857,869 bytes**, including the original LOCK and runner, byte for byte before executing the original static replay. Only the oversized inverse record is physically split; HIA, effects, source/client inverses and failures remain unchanged. [The separate remaining-owner package](tools/current_runtime/ordinary_f32_multiaxis_real_mean_remaining_owners_static_r46_v1/README.md), published in [c72dde57](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c72dde57d86e530b6cdbfe847f215b4a07f344c6), adds **45 files / 3,900,358 bytes** and uses that restored logical package. Both declared local CLI replays passed.

All **four changed complete owners**, relative to the fixed gradient-v2 parent, now have successful isolated before/after compilation: owner15 produces **695,856 bytes**, owner27 **955,320 bytes**, owner17 **581,936 bytes**, and `f32_f64_fill_joint_partition_r40_v1_extra_1` **812,792 bytes**, each below the unchanged 1 MiB object cap. The two later owners each add 75 executable-section bytes; their object increases are 80 and 72 bytes. The original compiler, all 14 limits, 330-second / 4 GiB outer envelope and 120-second compiler budgets are retained. The SSA repair renames 45 value definitions in four functions while preserving typed operations, effects and CFG; the original owner15 exit-2 failure remains recorded. Native ownership, weak-session finalizers and the protocol-abort path remain explicit. These isolated results are not summed into an image result; full linking, native Mean graph behavior, GC and legacy MeanBackward0 saved-field qualification remain open.

The feature is statically composed after all eight capacity stages in the exact order **gradient → genuine Mean → lifetime-v4 → SSA repair**: **4,410 functions / 24,231 external calls / 64 units / 82 source files / 14 clients**. All eight original capacity bodies, whole owner16/owner19 units, 44 parent inverse checks and 14 limits are retained. The composition passed with exit 0 and complete 2,379-byte stdout / empty stderr. Its **single actual SOURCE task is now running the complete uncached admission chain**; the recorded observation shows the first five of nine initial parent admissions complete and the sixth underway. No completed 4410 SOURCE result is claimed. The new cold entry is prepared only, and cold/program/behavior remain unqualified; cancelled earlier cold tasks transfer no qualification.

Two additional original PyTorch graph entries are published. [c02a823a](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c02a823a7381afe39739d944ebba0d0c55434513) adds [the complete `test_next_functions` entry](tests/f32_original_next_functions/README.md), **26 files / 967,262 bytes**, preserving its original 792-byte method and nine assertions; it covers the original generic Add graph. [797305bc](https://github.com/TrillionniumFoundation/HeptaTorch/commit/797305bc5c472f176a6d6896c0c0be8b35774e9f) adds [the complete `test_variable_traverse` entry](tests/f32_original_variable_traverse/README.md), **26 files / 950,309 bytes**, preserving the full original 601-byte method: two random draws, two views, one `gc.collect()` and one backward. The latter binds the actual source finalizers, retains no strong Tensor/Node/frame cleanup ledger and adds no manual release or extra collection. It requires the original eight-table Owner observation and complete wire replay. Its two transport comparisons are separate from the original method, which contains zero explicit assertions. Both packages passed their static preparation and complete public-file review; actual native/reference runs remain unbound, so neither publication establishes Mean graph or GC correctness.

All **four actual compiler children** succeeded with the original 14 limits, 330-second outer budget, 4 GiB memory and 120 seconds per compiler. Owner22 executable sections are **330,533→332,205 bytes (+1,672)** and objects **451,048→453,184 (+2,136)**. Owner27 executable sections are **748,293→755,667 (+7,374)** and objects **858,848→867,328 (+8,480)**. These increases remain explicit; no linked-image total is inferred. [CI 51840761775](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51840761775), published in [7aa60fac](https://github.com/TrillionniumFoundation/HeptaTorch/commit/7aa60fac39592c5d29d00ba699208d4498855560), passed all six steps; its complete 26,878-byte log reproduces the original 112,518-byte report hash. Native numerical behavior and gradients remain pending. The fixed upstream numerical entry retains six original small-input calls and two empty-slice calls, including multi-axis dimensions [0,2] and [1,3] and the original NaN requirement; the four dim_multi shape tests are not numerical qualification.

The **complete eight-stage capacity sequence plus no-grad mean** retains its actual **full exit-zero source result**: **4,405 functions / 24,130 external calls / 64 units / 82 source files / 14 clients**, with complete durable **17,833-byte stdout and empty stderr**. All **44 complete parent inverse records**, 25 historical labels covering 24 distinct sources, the eight capacity-stage bodies and the original 14 limits remain intact. Its collector, independent source-completion review and cold-request resolver also passed. The corrected **final4402, seven-stage4403 and eight-stage-plus-mean4405 cold tasks have now all been explicitly cancelled** during their original uncached source readmission. Their complete terminals record **exit -15**, with **9,262 / 4,676 / 1,229 stdout bytes** respectively and empty stderr; none timed out. The cancellation requests contain no reason or caller. Original source results remain valid; these cancelled tasks provide no new cold image or numerical qualification, and their execution has not been automatically restarted.

The **BatchNorm/LayerNorm affine-tail package is published** in [874bfdef](https://github.com/TrillionniumFoundation/HeptaTorch/commit/874bfdef3a82e94deeca7a7986ff7494f48e71ae): **320 files / 29,951,070 bytes**. [Complete HIA source and local replay](tools/current_runtime/ordinary_f32_normalization_affine_tail_static_r46_v1/README.md) preserve 284 original metadata records, whole transformations and symbolic effects, every original failure and all 14 limits. Independent review and root verification checked all raw files, Git blobs and 52 bounded transport groups. The fixed runner reproduces nine outputs and checks ten cutpoints, eleven helper blocks, fourteen guard partitions and eight vector cases. Its pinned CI is [03839b55](https://github.com/TrillionniumFoundation/HeptaTorch/commit/03839b558cb6e70fa4355975711b6636a6b50dde); [run 51807819908](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51807819908) passed all six job steps. Its complete 26,896-byte log reproduces the original 4,500-byte report hash; the API artifact metadata agrees with the upload log. **Fifteen of eighteen portable static packages** have verified hosted local replays. Published sources now total **3,394 files / 270,801,106 bytes**. The existing mean-gradient workflow remains queued. The two new genuine-Mean packages share [workflow commit 505f2efa](https://github.com/TrillionniumFoundation/HeptaTorch/commit/505f2efabda99486d50a8fb1db6b48f3dafd6bd4); its actual [run 51867221239](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51867221239) is **queued, with no steps started and no conclusion**. Publishing the packages or workflow is not a hosted pass. Full source, cold-image and behavior gates retain their original scope.

Both ordered compositions have now passed independent and root static review: NaN/PReLU after Gather gives **4,401 functions / 64 units / 24,129 external calls**; the following normalization stage gives **4,402 functions / 64 units / 24,128 external calls**. Each stage retains all 25 historical inverse labels across 24 distinct sources. The final tree retains seven direct-parent inverses and both standalone donor branches. Root reports are 80,145 bytes (`2e135142df7bf7eccbb8f65516403ffb2785c5daf63cf387a9ab3e1378d8f417`) and 91,271 bytes (`b6e9073b2e5f46826576973a3ac8b770138a0fbb1792850e77b877003c97f938`).

The combined unit 19 has **225/256 signatures, 4,820/8,192 instructions, 1,029 blocks and 419,478 source bytes**. The other 63 units remain byte-identical to the preceding composition. Common-image capacity still awaits an actual final build.

The **original final4402 source chain completed with exit 0**: **4,402 functions / 24,128 external calls / 64 units / 82 source files / 14 client files**. The complete 16,534-byte stdout and empty stderr are durable. All nine original parents, six additional parents, Conv, four V8 donors and three NLL donors finished; the independent terminal review checked **36 complete forward/inverse records**. The original cold task completed source readmission but failed before any compiler because its historical-build check expected the outer `FAIL_NATIVE_BUILD_ONLY` value where the inner builder records `FAIL`. Root verified the original records and the single-literal correction. The fresh corrected cold task was later explicitly cancelled during that complete uncached source readmission, with exit -15 and no timeout. The 64-compiler/one-linker plan and all 14 limits, the 14,400-second outer budget without MemoryMax and 330-second child budgets remain fixed. No new native image or behavior result exists. The original 3,918-case controls, five additional groups and separate AdamW 124 remain required after a successful cold build. The future post-cold program entry retains its two complete uncached admissions and the original 2 GiB budget. Its outer wall timeout is explicitly prepared as 3,600→28,800 seconds because the observed original source pass took 8,441.877 seconds including launch and terminal publication; it has not run.

Both final4402 and final4405 post-cold program requests bind the corrected cold-controller content through complete forward/inverse reconstruction. Their original program controllers, admission modules, two complete uncached source admissions, **3,918 original controls, five additional groups and separate AdamW 124** remain unchanged. Reviewed maximum outer resources remain **28,800 seconds / 2 GiB** for final4402 and **46,800 seconds / 2 GiB** for final4405; these are configured budgets, not elapsed-runtime claims. The program-completion binder is now prepared and independently reviewed against the complete original controls. It verifies the actual program terminal and complete **82-source / 14-client / 65-product** set before filling the original behavior requests, while preserving **14 CLI plus five integrated** comparison boundaries. Actual program inputs remain empty and no program or original behavior result is claimed.

A separate [two-cold CI run on `hia/continuation-20261215`](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51844703399), at commit `a7f2ce0678b4d84620dce9fc6a1f9adfb6e80918`, failed the original **1 GiB whole-output-tree limit** after cold-b. Diagnostic-v3 passed **12 storage tests** and limited independent review: it retains the first overflow through tail errors, marks incomplete ledgers, preserves the original small FAILURE when diagnostics exceed 64 MiB, and propagates SystemExit. Its six-file patch remains **unpublished**. The branch has since advanced 29 commits to [25f666ff](https://github.com/TrillionniumFoundation/HeptaTorch/commit/25f666ff5f5d661c84377982dbd1c778e62102f1); the current workflow uses `main64_source_cli_success_stdout_adapter_v1`, adds main4403 NLL and eleven finite stdout tests. The diagnostic is being rebased to that actual execution chain. The original 1 GiB total and 64 MiB file/report limits remain unchanged, and **capacity remains OPEN**. This continuation-branch result supplies no main-runtime or numerical qualification.

### Current common-source blocker

The original 4,388-function common loss/pool candidate failed linking with **104 KiB** of image-capacity shortfall. The separate metadata candidate compiled 64 objects but failed linking with **100 KiB** remaining; the separate Max/header composition failed with **96 KiB** remaining. These figures come from actual objects and the original layout rules.

The original ordered **4,392-function / 24,319-relocation** candidate completed all nine original parent admissions and its complete source/client inverses. Its original cold run has now finished: **64 objects compiled, original link rejected, no native image produced**. The complete failed run and streams are preserved. Its executable sections are **21,407 bytes smaller than the original common 4,388-function source**. Independent review of the original allocation rules and all actual objects gives **16,863,232 layout bytes: 86,016 bytes / 84 KiB over the unchanged 16 MiB limit**. This layout is **20,480 bytes smaller** than the original common candidate. The actual link still rejected and produced no native image.

The selected **v6** plan remains **4,393 functions / 24,233 relocations / 16 complete parent trees**. Its original source job completed all nine original gates and the additional fourteen-forward and Linear gates, then failed at the BatchNorm status comparison. The source object and limits matched; BatchNorm returned its valid dedicated success label, while the caller required the generic label. The complete **exit 1 / 3,441-byte stdout / 475-byte stderr** is preserved. Independent root review approved one exact assertion change: six explicit per-parent success labels, including the dedicated BatchNorm and ten-CFG labels. All source equality checks, original gates and other helper bytes remain unchanged.

The original **v7** plan remains **4,394 functions / 24,201 external calls / 17 complete parent trees**. Its earlier cancelled attempt and subsequent adapter failure retain their original exit codes, complete streams and failure ledgers. The exact two-literal line-boundary repair and all 29 request-order differences were independently and root reviewed.

The unique repaired V7 run completed the full original **nine-plus-six-then-Conv** source chain with **exit 0, 12,414 stdout bytes and zero stderr**. All 56 log lines are retained: 55 progress and nested-plan records followed by the complete `PASS_SOURCE_ONLY` result. Its SOURCE_PROOF is 425,222 bytes, SHA-256 `684e5525259d5f984cfed6261ad670327de112861dfe139c6d3918b96fa2103f`; its derivation is 1,085,717 bytes, SHA-256 `9a68397aa6d2a12250f82b964773f708b388af390e79ca7f5069b9f0260d762d`. The terminal collector and independent review also completed with exit 0, respectively 1,076 and 2,435 stdout bytes, and zero stderr. The root completion record binds all 17 parent inverses, the direct V6 inverse, 1,958 original output files and 2,172 directory members. The resulting completed-parent binding has now been accepted by both successor entry reviews. Original resources, 14 limits and complete cold-product checks remain intact.

The earlier NLL preview on the 4,392-function common source and the frozen v8 composition remain separately recorded. Frozen v8 is 4,394 functions / 24,193 external calls, with 22 inverse records checked against 21 distinct complete source/client trees. Its two original static-review failures and their complete corrections are preserved.

The **complete v8 → Next23 → six NLL forward CFG bodies → ten dimensions calls → Saved-tail composition has passed independent static review**: **4,396 functions / 64 units / 24,165 external calls**. It changes 14 old functions and adds two helpers, preserving all 4,394 old ABIs and owners, the other 4,380 bodies, all current 14 clients and six public native NLL components. The two Guarded8 NLL admission functions and the actual 6,737-byte common backward-check body were verified in their complete current context. All 25 labeled actual-parent inverses were checked against 24 distinct 82-source/14-client trees; the additional static-v8 inverse is retained separately. The original 20 output files and 2,330 stdout bytes were replayed exactly. All six original job records, both original failed attempts, and the independent reviewer's member-count correction are retained.

The NLL/Guarded8 static overlap is resolved, and **the actual V8 and final4402 entry bindings have passed independent and root review**. Their complete stdout streams are 1,872 and 1,799 bytes, both with exit 0 and zero stderr. The explicit fresh-parent change retains seven complete control inverses and 42 other original function bodies byte for byte. The running source chain keeps all original nine-plus-six-then-Conv gates, four V8 donor gates, three NLL donor gates and every donor's complete 65-product verification; Saved-tail still executes its nested Next23 validation. The earlier unbound preparation records and failed V7 adapter remain preserved, while the current execution uses the verified completed V7 parent. All 25 historical labels across 24 sources, seven direct parent inverses, two parallel donor branches and separate static V8 remain required. The earlier final4400 static entry review, its 39 outputs and 2,779 stdout bytes, and all 64 historical jobs with 455 aliases and original failures remain retained.

The independently reviewed **L1/MSE shared binary loop** is published as [HIA code and a portable local static replay](tools/current_runtime/ordinary_f32_l1_mse_static_r46_v1/README.md) in [6b6f6309](https://github.com/TrillionniumFoundation/HeptaTorch/commit/6b6f63091a2415dfdda167f234752663f92d2826): **189 files / 7,352,067 bytes**. The two original F32 entry prefixes, allocation flags, both gradient reads, the unused output read, scalar operation order, wrap increment, and record/direct-return distinction are preserved. Its full static review covers two complete 82-source/14-client parent trees, all zero and nonzero u64 mode values, 18 mode/cutpoint comparisons and all 13 helper blocks. The static tree is 4,395 functions / 64 units / 24,184 external calls. The portable replay checks the declared local transformation; the original complete source gates, cold build and behavior run remain required. The first parser-adapter failure is retained.

The same L1/MSE transform has passed ordered static composition on complete V8+NLL: **4,397 functions / 64 units / 24,156 external calls**, preserving all six NLL components and both Guarded8 guards. That composition reconstructed two complete final parent inverses. Its subsequent **concrete final4397 entry preparation** has now independently recomputed **all 25 historical inverse records across 24 distinct parent sources** to the final tree, plus separate direct static4396 and actual common4392 inverses. The 9 utilities and 11 original gate functions remain byte-identical. Root entry receipt: 4854 bytes, SHA-256 362cff806760a21cd436d784dfd8397ab70000f011ac5b2d6e5a91b12962a0aa. The completed V7 parent, V8 entry review and final combined entry review remain null; the prepared entry creates only the final tree after those actual bindings are supplied.

The independent **L1/MSE reduction shared loop is now published** in [69e2596](https://github.com/TrillionniumFoundation/HeptaTorch/commit/69e25968aad20ed96c0bc2a41929006e7c20971a): [268 files / 12,725,223 bytes](tools/current_runtime/ordinary_f32_loss_reduction_static_r46_v1/README.md). Its complete local replay passed 17 cutpoints, 10 helper blocks, 12 entry partitions, 14 self-guard partitions and 34 called ABIs. Original MSE dense dispatch, sequential accumulation, optional division, reads and record order remain exact. The separately reviewed full static tree is 4,397 functions / 24,160 external calls, with two complete 82-source/14-client parent inverses. Publication root receipt: 4,980 bytes, SHA-256 42569e9fbc0756f869d92304f5a9d3f232aeb3eeeb534256a1b25f5c76c262b2. All 12 original jobs and three failures are preserved, including the unchanged root stdout and its separate controller-identity correction.

The **unary/nograd shared loop** is published in [7b47fb0f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/7b47fb0f1febb4960f3e0fa9ce61e3dbae1a28e3): **320 files / 37,049,251 bytes**, with pinned local-static CI in [09358294](https://github.com/TrillionniumFoundation/HeptaTorch/commit/09358294e996a36685915f93126f7fa21bf239d4). The local replay verifies 12 cutpoints, eight helper blocks, 20 prefix partitions and 14 guard partitions. It preserves the original gradient-field read in nograd mode, allocation arguments, scalar operation order and record/direct-return distinction. Its portable root review binds every original byte and all 320 public members. [Portable source and replay](tools/current_runtime/ordinary_f32_unary_nograd_static_r46_v1/README.md).

The **Gather/IndexSelect shared loop** is published in [44afe6f9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/44afe6f9175e3ecbcf61999fec8db28fa7055326): **921 files / 38,733,712 bytes**, with pinned local-static CI in [e5bf2771](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e5bf2771786ef1d0bc0743b705613acf3ed69ef1). Its complete local replay verifies 31 cutpoints, 24 helper blocks, four prefix partitions and 14 guard partitions. Original per-test IndexSelect count reads, precomputed Gather count, two descriptor reads and owner read after allocation are retained. [Portable source and replay](tools/current_runtime/ordinary_f32_gather_index_select_static_r46_v1/README.md). Ordered binary/reduction4398, unary4399 and Gather4400 compositions have passed root static review, preserving 25 historical labels across 24 sources and three, four and five direct parent inverses respectively. The 4400 composition has 64 units and 24,133 external calls. These remain static source results pending the original complete source, cold and behavior gates; the common image has no new measurement. L1/MSE, loss-reduction, unary, Gather and NaN/PReLU hosted local static replays have all passed. The BN/LN hosted run remains queued.

Hosted default source checks have now succeeded for [Saved-tail](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51767856556) and [Six-forward/dimensions](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51768470143). Their complete logs bind the published code, fixed namespace pins, full source reconstruction and original inverses. Cold building was explicitly disabled in both runs; these results add no new image or behavior qualification. The new L1/MSE local-static workflow is published in [5a4d75da](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5a4d75da20a20e49d9dc035b52f40a3aa8b42e2f) and [its first run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51777544689) has succeeded. The complete 26,686-byte log verifies the exact checkout, fixed LOCK and entry pins, all six job steps and the same 2,464-byte local replay report. The loss-reduction local-static workflow is published in [11cdaa7](https://github.com/TrillionniumFoundation/HeptaTorch/commit/11cdaa77c62d369fa96162d91855312b915ee94e); [run 51779951278](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51779951278) has succeeded, as have [unary run 51786466607](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51786466607) and [Gather run 51789780933](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51789780933). Their complete logs are 26,739, 26,714 and 26,895 bytes, with all six job steps successful and the original 3,569-, 3,884- and 3,846-byte local reports exactly matched. Both local workflows pin their complete package lock and entrypoint and preserve all output logs.

The separate eight-function finish16 sharing proposal remains **HOLD**: local terminal effects and complete source inverses passed, but the complete dtype-zero/rank-at-most-four invariant for every internal incoming node has not been established. It is excluded from actual source integration.

The original **86,016-byte / 84 KiB** common-image deficit remains open. No new common image has been measured and isolated gains are not added. The final candidate still requires actual source admission, a cold build within the original 16 MiB limit, and the unchanged original NLL252 behavior run. The earlier two NLL252 failures and all prior image qualifications remain separate.

The new **Dropout/IndexedAdd** source capsule is published at [0ae14388](https://github.com/TrillionniumFoundation/HeptaTorch/commit/0ae143882ffee4273681ec4418b7a794a5036055). Complete dual-parent scope, actual source and 65-process cold build, independent root review, public reconstruction and all 35 exact Git blobs passed. Against its fixed parent it measures **-5,405 text bytes / -4,096 image bytes**, leaving **4,096 bytes**, with the other 62 objects unchanged.

The bounded increments have distinct recorded source, cold, publication and behavior states:

| Candidate | Confirmed result | Remaining step |
| --- | --- | --- |
| Eight guarded F32 functions | Source, original 65-process cold build and independent reviews pass; **-7,451 text / -8,192 image bytes**, 8,192 bytes headroom; other 61 objects identical | Source [a69ae9ef](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a69ae9ef25dc4206e34065c487ee5dd88ce69f64) and CI [f9e2d7b0](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f9e2d7b06b32c7839d74e697fefc8f09d40789f3) published; behavior remains open |
| Conv post-mode dead parameters | Complete source/cold and portable root reviews pass; **-1,008 text / -4,096 image bytes** against Mode, 32,768 bytes headroom | Source [18015d50](https://github.com/TrillionniumFoundation/HeptaTorch/commit/18015d5058b74ae08197bc7f063b1dbf94bc62f2) and CI [ef9e3ee4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ef9e3ee48731bd42beaabbb88441a606c874f106) published; behavior remains open |
| Next bounded CFG batch | All 23 screened bodies and eight changes reviewed; original source, 65-process cold build and independent reviews passed; **-1,415 text / 0 image-byte change, 0 headroom** | Source [f8fb6f70](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f8fb6f7035416c081594acfeba28bdc816ae8056) and CI [c0da5d6e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c0da5d6ed4f993c6867d43563ad9a5936e14c33c) published; behavior remains open |
| Legacy rank-4 F32 pooling | Original source, 65-process cold build and independent reviews pass; **-2,524 text / -4,096 image bytes** against Conv pair, 32,768 bytes headroom | Source [405d8a3f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/405d8a3fac1789a16840ffc3b80d2ce6d41237ea) and CI [9e835299](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9e8352991bc1e019e0718ea754c40832e363a355) published; behavior remains open |
| NLL Saved-tail after next23 | Original source, 65-process cold build and independent reviews passed; 4,375 functions / 24,034 external calls; **-4,458 text / -4,096 image bytes, 4,096 bytes headroom** against fixed 3e for the whole path | Source [5f3a6c9f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5f3a6c9f88aa8b8dbdd5bd9afc6b4c615484ea9e) and CI [b0927759](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b09277591bc449c1bec0b16eb7c2d1c8cc3e0ed5) published; original NLL252 behavior **0/252** |
| Six NLL forward CFG bodies and ten dimensions calls | Original source, 65-process cold build and independent reviews passed; 4,375 functions / 24,044 external calls; **-6,898 text / -8,192 image bytes, 8,192 bytes headroom** against fixed 3e | Source [977b237e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/977b237ebe072b544614f653452167f5c0023452) and CI [549c96da](https://github.com/TrillionniumFoundation/HeptaTorch/commit/549c96daaad616b1bf48b082d592feb7da56a6ff) published; original NLL252 behavior **0/252** |

### Original NLL252 behavior on the two capacity branches

The unchanged original 252-case NLL plan was actually captured and compared on both exact capacity images. **Both populations failed 0/252**; each separately passed all 252 Owner checks and all 252 fresh wire replays. A successful capture/comparison process exit does not change the failed population result.

Each population contains **124 functional calls missing `nll_loss` and 128 module calls missing `NLLLoss`**. Independent read-only diagnosis read all 504 actual case files and 252 reference files. The two candidates have identical semantic outcomes and byte-identical comparison reports; their whole RESULT files differ because their original records differ. Both retain the exact fixed 3e clients. They also retain the earlier backward-check and Saved dispatcher, and lack all three added direct-NLL Saved helpers. The full common4392 source contains the later NLL client and native component.

These failures identify an integration gap; they do not establish numerical equivalence of the optimized NLL bodies. The next behavior run must use a complete common candidate with its NLL component and clients, after it passes the unchanged image limit. The old qualified NLL252 result and the older 3,918-case result are not transferred to either capacity branch. The original failures, controls, reference data and comparison policy remain fixed.

The next bounded CFG batch reduced executable sections by 1,415 bytes but its native image still occupies exactly 16,777,216 bytes. Its complete product and portable reviews passed before publication; behavior qualification remains open. Saved-tail includes next23 in its measured candidate. The six-forward/dimensions candidate follows its own fixed 3e path and does not include Saved-tail or next23. Their measured gains are recorded separately. The current common source's `pool2d` is a 313-byte wrapper around `avgpool2d_options_r46_v1`, whereas the Legacy Pool capsule transforms a 14,937-byte legacy body. Those complete before-images do not match, so the legacy transformation cannot replace this public wrapper and its isolated 4 KiB gain is not added to the common candidate. The execution interface recovered after a read/start timeout; the original job identities and failures were retained. Pooling was dispatched once after its original entry could be read again.

Four private F32 Conv kernels completed their original source and 65-process cold build but measured **+1,293 text bytes / 0 image-byte change**. Independent review confirmed the regression; this capacity proposal remains rejected and is not inserted into v7. Complete original failures and repairs remain preserved.

### Reproducibility and remaining scope

Pinned workflows remain published for all thirteen recent capacity capsules. Root has now reviewed the complete logs, checkout commits, namespace/entrypoint pins, every job step and final structured results for these eight additional successful runs:

| Successful hosted run | Actual execution |
| --- | --- |
| [Next23 51761426725](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51761426725) | source only |
| [post-mode 51752027069](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51752027069) | source only |
| [Guarded8 51755747304](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51755747304) | source only |
| [Legacy Pool 51756049983](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51756049983) | source only |
| [Conv mode 51740989497](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51740989497) | source only |
| [Dropout/IndexedAdd 51747347327](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51747347327) | source only |
| [Conv pair 51735601073](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51735601073) | source + exact cold65; image 16,748,544 B |
| [Gather/Concat 51733146255](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51733146255) | source + exact cold65; image 16,773,120 B |

Saved-tail [51767856556](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51767856556) and Six-forward/dimensions [51768470143](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51768470143) retain their reviewed source-only success. The previously reviewed [Shrink 51729408395](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51729408395), [ten CFG 51731780450](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51731780450) and [BatchNorm 51732455352](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51732455352) each retain source and all65 cold-product success. Their exact published native hashes remain unchanged.

Conv pair produced native SHA-256 e54745cd328b9fc82c9cf5a8f8bf48fd7e6d61a20e414cefcb279c895d0eef96, and Gather/Concat produced b38c5d809230ef49266fbc85685205c5ff4481317e53d132cdf74576b18deccf. These are their individual images. None of these runs executed a new numerical behavior population or closed the common-image deficit. The six source-only runs explicitly had their cold-build flag set to false. Original optional cold paths and all14 limits remain enforced.

Artifact IDs, sizes and uploaded ZIP digests agree between GitHub metadata and the complete logs. Archives have not been downloaded or independently inspected. Every former queued observation remains in the machine-readable history; current records state the observed terminal scope. L1/MSE, loss-reduction, unary, Gather and NaN/PReLU now have verified hosted local-static successes. BN/LN remains queued. This local replay does not execute source admission, cold building or native behavior.

The default runtime has not been promoted. The full production acceptance registry remains **HOLD: native 0/2,590, derivative 0/688, subsystem 0/17**. These are full-contract admission counts, not implemented-function counts or passing bounded observations. Full dtype/layout/device behavior, views and mutation, reverse/forward/higher-order differentiation, modules/optimizers/RNG/serialization, accelerators/distributed/compiler/export/data pipelines and final packaging still require their original gates. Existing F64/Saved/source-admission failures remain open.

See [current audit](docs/current-audit.md), [machine-readable progress](docs/qualification/r46_current_native_progress_v1.json) and [source CI records](docs/qualification/r46_current_native_snapshot_v1/ORDINARY_F32_API_SOURCE_CI.json) for the separate source, cold, behavior and publication states.

## Historical snapshot through revision 19

HeptaTorch implements tensor arithmetic, differentiation, allocation and training updates in native HIA machine code. The Python client carries public API objects and protocol encoding. At revision 19, the published cumulative candidate was `92205736`: **all 3,822 fixed observations passed on this exact image**, comprising the original 3,354 observations, Frac 168 and Conv2d 300.

### Revision 19 cumulative source and CI

[d3cc3b2f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d3cc3b2f1795a02c0d556d883f56ea853dc44849) publishes the complete [Conv2d, Frac and capacity source](tools/current_runtime/ordinary_f32_api_conv_frac_capacity_r46_v1/README.md): **121 files, 41,021,900 bytes**, all 82 source inputs and 14 client files, 4,364 HIA functions in 64 units. Restoration verifies 1,294 members and 606 unique content blobs. All four complete component parent source/client trees are reconstructed in both directions. The **16,756,736-byte** image leaves **20,480 bytes** under the unchanged 16,777,216-byte limit; its SHA-256 is `92205736850da46b66498565526833c6dab8a41975eac8ffb17e9e6bd68000d5`.

The [qualification summary](tools/current_runtime/ordinary_f32_api_conv_frac_capacity_r46_v1/QUALIFICATION_SUMMARY.json) records all 18 groups, 3,794 fresh replays, 3,752 ordinary Owner sessions, 168 bounded-message ownership audits and 28 configuration cases. Each group retains its original comparison policy. Existing mixed-dtype and bounded Saved controls retain their original scopes. The old Frac 89/168 result and all 79 failures remain reconstructible; the repaired image closes these differences through actual incoming-gradient alias ownership.

[9f690934](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9f6909346615d422f0cd5e3c0f207811451d26aa) publishes the [independent source CI](tools/ci/ordinary_f32_conv_frac_capacity_rebuild_r46_v1/README.md). Its completed local run restored every member, reconstructed the four complete parent trees, recomputed all 18 frozen comparison groups and freshly compiled all **65 exact products**. It also independently reconstructed the full **24,071-relocation** linker request. [GitHub run 51655828403](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51655828403) passed; its complete job log, all six successful steps and artifact metadata were verified. These CI checks recompare existing observations and cold-build source; new runtime behavior is counted only from the separate actual execution records.

### Other published image qualifications

| Source package | Exact image | Actual result on that image | Source commit |
| --- | --- | ---: | --- |
| [Frac incoming ownership](tools/current_runtime/ordinary_f32_api_frac_incoming_r46_v1/README.md) | `5323657c` | **3,522/3,522** | [2e009a0f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/2e009a0fee5f64a6bd5f58cbbf950a1b88ca7974) |
| [Conv2d](tools/current_runtime/ordinary_f32_api_conv2d_r46_v1/README.md) | `365c5ddd` | **300/300** | [c9274e1f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c9274e1f20ad153ce5c4fe979efb7186d60641da) |
| [Adam](tools/current_runtime/ordinary_f32_optim_adam_r46_v1/README.md) | `6b28f8d9` | **96/96** | [cfffcd30](https://github.com/TrillionniumFoundation/HeptaTorch/commit/cfffcd303d722d6db678ab1e27c765126a12fd26) |
| [Generator / Dropout](tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1/README.md) | `0574231f` | **326/326** | [c0056ed9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c0056ed92001747102dd6c5df97810c5b53d1472) |

All four packages have published independent source CI with completed local validation and verified successful GitHub hosted runs; the [CI ledger](docs/qualification/r46_current_native_snapshot_v1/ORDINARY_F32_API_SOURCE_CI.json) records each exact source lock, hosted result and artifact. The earlier 4b2f hosted gate is now verified successful with its original 79 expected Frac failures preserved.

Conv2d and Frac are integrated in the 3,822-case cumulative image. Adam and Generator/Dropout still require integration into that image and fresh execution of their full populations. Scores from distinct images are retained separately.


### Published NLLLoss and AvgPool2d

| Complete source package | Exact image and actual fixed population | Published files | Source commit |
| --- | --- | ---: | --- |
| [NLLLoss](tools/current_runtime/ordinary_f32_nllloss_r46_v1/README.md) | `5433bb15`: **252/252**, including 252 Owner audits and fresh replays | **78 / 39,247,466 bytes** | [2b1e3b15](https://github.com/TrillionniumFoundation/HeptaTorch/commit/2b1e3b1537ce8421947ad7ec2dbccef74ac4ddb0) |
| [AvgPool2d](tools/current_runtime/ordinary_f32_api_avgpool2d_r46_v1/README.md) | `a2e76c3a`: **624/624** on one image: Pool 256, Generator/Dropout 326 and bounded messages 42 | **146 / 65,053,655 bytes** | [f5348752](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f534875284255c6e7c847566ad8ea47924542ceb) |

Both complete source namespaces have been checked against the final remote trees. Their public entries restore all 8,182 and 19,000 members respectively, reconstruct five and eleven complete parent source/client trees, verify the original stored comparisons and Owner/wire records, and freshly rebuild all 65 exact products. Each image is 16,777,216 bytes with zero remaining image space under the unchanged limits. These populations retain their original scopes and remain separate from the cumulative 3,822-case image.

Both pinned source workflows from [9687f04f](https://github.com/TrillionniumFoundation/HeptaTorch/commit/9687f04f75c20d71555ef689e3a6a49619f030a9) have now passed on GitHub: [NLLLoss run 51668406186](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51668406186) and [AvgPool2d run 51668406102](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51668406102). All six steps succeeded in each job. The complete decoded logs show exact agreement with all five previously bound public stages: restoration, source verification, stored qualification, privacy and the 65-product cold build. Their rebuilt native image hashes match the published images. Archive IDs, sizes and SHA-256 digests match the upload logs; the archives were not independently downloaded. These jobs reconstruct source and validate the saved comparisons; they do not execute new native or PyTorch behavior.

### Published Adam capacity increment

[47d65f77](https://github.com/TrillionniumFoundation/HeptaTorch/commit/47d65f77e0903b1e7bbb939310a16fedcae4f250) publishes the [Adam capacity increment](tools/current_runtime/ordinary_f32_optim_adam_capacity_r46_v1/README.md): 15 files and 244,325 bytes. It preserves the full correction-table mapping and original normal/AMSGrad operation order, reduces its target module by **2,470 bytes of machine code** and **2,712 object bytes**, and leaves the other 63 objects identical. The complete image remains 16,773,120 bytes; this standalone change does not cross a page boundary.

The new image `1609e4b0` passed a fresh **96/96** original Adam population, with all 96 Owner and replay checks. Its public entry actually reconstructed the complete parent and rebuilt all 65 exact products. [4224d7af](https://github.com/TrillionniumFoundation/HeptaTorch/commit/4224d7af8b36d2d5d5a6b556230eb558b5ebc0ad) adds its pinned cold-build CI. The compact increment includes the comparison rows and exact observation identities; full wire evidence remains in the retained execution records. The portable entry verifies source and cold products. [GitHub run 51661801921](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51661801921) passed; all six steps, the complete job log and archive metadata were checked. Its cold image and report match the independently executed local entry.

### Active implementation work

Cumulative integration continues for the independently published Adam, Generator/Dropout, NLLLoss and AvgPool2d components. Every affected original population must execute on the resulting image. CrossEntropyLoss and MaxPool2d implementation is also active against frozen reference matrices.

Source-only capacity image `82cdfa99` leaves 45,056 bytes under the original image limit and inherits no behavior score. The 4,372-function cumulative selector candidate compiled all 64 objects, but the original linker still returned exit 2 without an image; the new 3,918-case target has not executed. An independent read of the original allocation rules, all 192 existing objects from the base and two cumulative attempts, and all three ordered link requests confirms a 16,785,408-byte aligned layout for both cumulative attempts: **8,192 bytes above the unchanged limit**. The selector reduces actual code by 1,312 bytes but does not cross the required page boundary. This is a static allocation check, not an instrumented control-flow trace; later linker checks are not assumed successful. Complete prior failures remain in the progress ledger.

The [contract-obligation map](tools/contract_obligations_r46_v1/README.md), published at [7d2a19b4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/7d2a19b43647e24027c369b9a6934355e8d4ebcc), preserves all 2,590 schemas, 688 derivative declarations and 17 subsystem identities. Its 196 native-name matches identify candidate implementations.

Full-contract acceptance remains **HOLD**: native **0/2,590**, derivative **0/688**, subsystem **0/17**. The default runtime remains unpromoted. All original admission requirements, unresolved Saved and dtype/device contracts, and the existing stop on F64 geometry/high-rank work remain in the ledger. The following sections retain separately scoped historical implementation records.

### Reconstructible increments on main

| Published source | HIA image | Implemented and actually qualified scope |
| --- | --- | --- |
| [PReLU/Tanhshrink/capacity](tools/current_runtime/ordinary_f32_api_prelu_tanhshrink_capacity_r46_v1/README.md), [c2ed08bd](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c2ed08bd0677c1ceb044f3640fbdd9a7b439f0b5) | 4352 / 64; `4b2f88be`; 16764928 B | Original3354/3354 pass; Frac89/168 with79 open; complete70-file source, four parent inverses and exact cold65. |
| [Tanhshrink cumulative APIs](tools/current_runtime/ordinary_f32_api_tanhshrink_elu_shrink_softsign_r46_v1/README.md), [5d8df0e0](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5d8df0e05c6b1ab62f889910bfc29494302a4ff9) | 4352 / 64; `fa36c81b`; 16728064 B | 3050/3050 actual same-image passes; 54 files, source82/client14, 3 complete parent inverses and cold65. |
| [ELU/Shrink/Softsign](tools/current_runtime/ordinary_f32_api_elu_shrink_softsign_r46_v1/README.md), [e92d75e4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/e92d75e4d1677845eb68959e5640a108e5369c51) | 4352 / 64; `3cfc3353`; 16723968 B | 2850/2850 actual same-image passes; 53 files, source82/client14, 4 complete parent inverses and cold65. |
| [ELU/Softplus/Mish](tools/current_runtime/ordinary_f32_api_elu_softplus_mish_r46_v1/README.md), [5104fb7e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5104fb7e27bc77994a3b0ef2424972bfdbcec08c) | 4352 / 64; `db21fc76`; 16723968 B | 2258/2258 actual same-image passes; 47 files, source82/client14, 3 complete parent inverses and cold65. |
| [Softplus/Mish shared F32](tools/current_runtime/softplus_mish_shared_fp_r46_v1/README.md), [3d896cef](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3d896cefb98bece5218c686d4706a8f955bbb142) | 4352 / 64; `c92e25e5`; 16723968 B | 1848/1848 actual same-image passes; 58 files, source82/client14, 4 complete parent inverses and cold65. |
| [ELU/CELU/SELU](tools/current_runtime/ordinary_f32_api_elu_r46_v1/README.md), [b56f93b4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b56f93b47c1c8f0ba57fc22b19bdade49be212a0) | 4328 / 64; `e4cdaecf`; 16670720 B | 410/410 actual same-image passes; 45 files, source82/client14, 3 complete parent inverses and cold65. |
| [Shared F32 arithmetic](tools/current_runtime/ordinary_f32_api_shared_fp_r46_v1/README.md), [a441df3c](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a441df3cfed09ddb6e744429ff8ff379b77b70a6) | 4348 / 64; `71eb3bda`; 16715776 B | 1648/1648 actual same-image passes; 57 files, source82/client14, 4 complete parent inverses and cold65. |
| [Softplus/Mish integration](tools/current_runtime/ordinary_f32_api_softplus_mish_r46_v1/README.md), [5df946b3](https://github.com/TrillionniumFoundation/HeptaTorch/commit/5df946b331b1ec6a968c7f5e483b43af4d669781) | 4352 / 64; `7f8c2cf8`; 16756736 B | 1848/1848 actual same-image passes; 35 files, source82/client14, 3 complete parent inverses and cold65. |
| [Mish and original regressions](tools/current_runtime/ordinary_f32_api_mish_r46_v1/README.md), [2a627ba6](https://github.com/TrillionniumFoundation/HeptaTorch/commit/2a627ba6dea4807c87956687a5d1e26b3a37c2fc) | 4348 / 64; `1ad38f8f`; 16748544 B | 1648/1648 actual same-image passes; 86 files, source82/client14, 3 complete parent inverses and cold65. |
| [Ordinary F32 activation APIs](tools/current_runtime/hard_ordinary_f32_api_r46_v1/README.md), [83210a91](https://github.com/TrillionniumFoundation/HeptaTorch/commit/83210a91c51af230d48c132e288ec4732e302da9) | 4,328 / 64; `cb9afb18` | Hardtanh/ReLU6 252/252, LeakyReLU/Threshold 324/324 and original messages42 all pass on one image. Complete source82/client14, three parent inverses and exact cold65 are public. |
| [Hardswish normalization integration](tools/current_runtime/normalization_hardswish_combined_repair_r46_v1/README.md), [fbc5f2b4](https://github.com/TrillionniumFoundation/HeptaTorch/commit/fbc5f2b4a8a571ef025dd8cbaa7099c3fd0473e7) | 4,328 / 64; `91c67ab8` | Four original Hardswish160/32 and Hardsigmoid160/32 groups all pass on one image; original333 and normalization494 also pass with separately recorded client scopes. |
| [F32 Parameter leaf repair](tools/current_runtime/normalization_activation_parameter_repair_r46_v1/README.md), [6d5ca86e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/6d5ca86e6f96ba92c6961c2625918c978644176b) | 4,320 / 63; `8dcd8b04` | Original160/160 and32/32; same-image LayerNorm180, Copy36 and messages42 pass. |
| [Cross-dtype Saved repair](tools/current_runtime/normalization_activation_saved_repair_r46_v1/README.md), [b51e38f9](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b51e38f957ac0e4d5e1625fc55ee4a4cf9bb770c) | 4,319 / 63; `913db7e7` | Original150/160 and32/32; same-image LayerNorm180, Copy36 and messages42 pass. Ten Parameter cases remain in this historical version. |
| [Combined normalization / activation repair](tools/current_runtime/normalization_activation_repair_r46_v1/README.md), [df24dccf](https://github.com/TrillionniumFoundation/HeptaTorch/commit/df24dccf19353b57f374f8f641ff6ed089ddd2bd) | 4,316 / 63; `e4babb46` | Self-contained HIA source, complete parent/donor inverses and cold64; original joint160 140/160 and mutation32 22/32. All remaining failures are retained. |
| [Native normalization dtype conversion](tools/current_runtime/normalization_dtype_cast_r46_v1/README.md), [a4426f3c](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a4426f3c75a45b48bd74ec85e2839814c986aa86) | 4,233 / 52; `ab18f744` | Public reconstruction, cold53 and original534 pass; the original F32/F64 normalization and training/composition controls retain their separate results. Saved24 remains 18/24. |
| [Native LayerNorm public API](tools/current_runtime/layernorm_normal_api_r46_v1/README.md), [36972c4e](https://github.com/TrillionniumFoundation/HeptaTorch/commit/36972c4ebac399572981ac2b010ea73fe700afef) | 4,234 / 53; `a25ac905` | Public reconstruction, cold54 and original180 pass under the original numerical tolerances. All 241 raw-bit differences are retained. Original338, 2130+14, identity16, Copy36, training8/composition52 and Saved204/messages42 pass on this image. |
| [Native Hardswish inplace](tools/current_runtime/hardswish_inplace_r46_v1/README.md), [11b22c95](https://github.com/TrillionniumFoundation/HeptaTorch/commit/11b22c9573bc3beb04bed7e6303c5836d89584a6) | 4,219 / 54; `f6754852` | Public reconstruction, cold55 and original208 pass, including exact IEEE payload/metadata comparisons and complete Owner/replay. All declared numerical and structural regressions pass on this same image. |
| [Native Hardsigmoid inplace](tools/current_runtime/hardsigmoid_inplace_r46_v1/README.md), [7a25990b](https://github.com/TrillionniumFoundation/HeptaTorch/commit/7a25990bcf7640738e9f4be90e95c6c9ee451e63) | 4,211 / 52; `4f35983d` | Public source reconstruction, cold53 and original208 pass; all original numerical, training and structural groups listed below pass on the same image. |
| [Integrated public clients](tools/current_runtime/hardsigmoid_client_integration_r46_v1/README.md), [f51de766](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f51de766c2f8be44533dc09a895e495e912f3406) | Same `4f35983d`; complete client14 | Public methods200, assignment80+ownership4 and postassignment8 pass. Separately bound Hardsigmoid208 also passes on the exact combined client. |
| [Cumulative 4148 source](tools/current_runtime/cumulative_union_4148_r46_v1/README.md), [69a02b2](https://github.com/TrillionniumFoundation/HeptaTorch/commit/69a02b2bd445fe7c17d222e1ae22d384de5ba068) | 4,148 functions / 44 units; `afb549a5` | Complete cumulative source and its original evidence. Its historical F64 regression remains 56/72; those failures are retained as the corrective baseline. |
| [F64 saved-state repair](tools/current_runtime/f64_highrank_saved_r46_v1/package/QUALIFICATION.json), [exact package restoration](tools/current_runtime/f64_highrank_transport_r46_v1/README.md), [a2925d3](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a2925d3eb20292e0966286e673bf9845f9f61820) | 4,148 / 44; `ac781dca` | Two whole HIA functions repair high-rank rejection atomicity, retained-gradient effects and Saved-error typing. Original F64 338, F32 333, Saved 204 and messages 42 pass. The original72 population is part of338. [Identity 16 and Copy 36](tools/current_runtime/repaired4148_query_regressions_r46_v1/README.md) also pass on this image. |
| [Complex scalar multiplication and sum AD](tools/current_runtime/complex_dense_scalar_ad_r46_v1/README.md), [ff132e5](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ff132e5ad3d0cee362e9bb671444cea1c356ce20) | 4,171 / 46; `56c3dc61` | Native tracked complex scalar multiplication, global sum and explicit complex-seed backward. The original2, Complex35, Complex56, training8 and composition52 pass again through the public reconstruction/build/qualification entry. |
| [F32 normalization modules](tools/current_runtime/normalization_modules_r46_v1/README.md), [b957aef](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b957aef4fcb4571dc28654e3d01b525e4b26c567) | 4,148 / 44; `72f205d8` | `nn.Softmax`, `nn.LogSoftmax`, `nn.Softmin`, `nn.Softmax2d`, public gradient-node inspection and native non-last-axis numerical repairs. Public 494 passes after complete source reconstruction and 45 cold processes. Original 2130+14, identity 16 and Copy 36 also pass on this same image. |
| [Unified normalization and Complex](tools/current_runtime/normalization_complex_union_r46_v1/README.md), [013c6c1](https://github.com/TrillionniumFoundation/HeptaTorch/commit/013c6c153c13857398ed7e3e0ac7b8f2a15514b9) | 4,171 / 46; `18c2130b` | Complete 377-file portable package. Public reconstruction, cold47, normalization494, F32333, Complex2/35/56, training8 and composition52 pass; the four same-image structural groups are archived in full. |
| [Independent constructor and R3 source proofs](tools/current_runtime/original35_independent_domains_r46_v1/README.md), [3171449](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3171449ee6829e83a05a111d928ae6a10d5290cd) | Source-only qualification on the complete 4,171-function 18c map | The original27 constructor functions and six roots, R3 original10 budgets and six negative controls replay from 138 restored files. The frozen independent constructor review preserves five rejected whole-function mutations. |

The F64 delivery keeps 173 original Git paths and a separately published 25-part transport for the largest archive. Its public materializer restores all 174 original files and 44,685,345 bytes exactly, including the unchanged 162-file inner package. The unchanged original evidence verifier then validates 17,577 archive members, 90 source members and 99 control members. The original failure reports remain available. See [the current publication and execution identities](docs/qualification/r46_current_native_progress_v1.json).

The normalization comparison keeps its original exact-word policy for finite values, infinities and signed zeros, and its original both-NaN rule with complete words retained. The 0/494 baseline and 467/494 first successor are preserved beside the final 494/494 result. Each linked package records its exact source, executable, reference, CPU settings and case population.

### Earlier combined image: 4171 functions

The actual merged image is `18c2130be5bbe9b4411d7e5d1ccbbd42442d9c584f47d72a43c2384136130f7f` (15,917,056 bytes): 4,171 functions, 46 units, 64 source files and 21,568 external calls. Complete source/client inverses preserve the eight whole-function changes and three client-file changes relative to the Complex source. All fourteen toolchain limits remain fixed.

Ten original populations have executed successfully on that same image: normalization494, F32 333, Complex35/56, training8, composition52, F64 338, original2130+14, identity16 and Copy 36. These populations overlap and are not added into a unique coverage total. The [frozen combined handoff](docs/qualification/r46_current_native_snapshot_v1/UNIFIED_HANDOFF.json) and [independent four-group handoff](docs/qualification/r46_current_native_snapshot_v1/STRUCTURE_HANDOFF.json) retain their actual inputs and process authorities. Independent public source reconstruction, cold compilation and normalization/Complex/training qualification have passed. The complete portable package is published in `013c6c153c13857398ed7e3e0ac7b8f2a15514b9`: 377 files / 73,574,573 bytes, with exact remote Git object, mode, size and directory-membership verification.

### Float64 normalization successor: fixed matrices and remaining Saved cases

A separately rebuilt successor contains 4,195 functions in 49 units, 67 source files and 21,866 external calls. Fifty cold processes produce the 16,007,168-byte image `41d3ce9eeab2d438134a138813349cb1465422b776cfb2f5a6de735b4ede314b`. Its complete source inverse records twelve whole-function changes, twenty-four new HIA helpers and three byte-identical owner moves, with all fourteen toolchain limits unchanged.

The fixed Float64 normalization matrices pass **494/494 + 228/228**, retaining the original exact-word/NaN comparison and CPU policy. All 694 native sessions have complete Owner checks and fresh wire replay. On the same image, F32 normalization494, F32333, Complex2/35/56, training8, composition52, F64338, original2130+14, identity16 and Copy36 also pass. These populations overlap. The [fixed comparison](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_722_V5.json), [qualification handoff](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_HANDOFF_V5.json) and [four-group structural handoff](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_STRUCTURE_V5.json) preserve complete identities and process authorities.

Saved24 remains **12/24**: six output-mutation cases differ in error text, and six output-alias cases fail at the AsStrided entry. All 24 Owner/replay observations are retained in the [unchanged comparison](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_SAVED24_V5.json). The [complete public package](tools/current_runtime/f64_normalization_r46_v1/README.md) is published in [bca4211](https://github.com/TrillionniumFoundation/HeptaTorch/commit/bca4211407ef83c0ceef49d98fc62af2045da17b): **573 files / 135,800,063 bytes**. Public source reconstruction, cold50 and fixed Float64722/F32/Complex/training/composition groups have actually executed. All 22 archives were materialized: 157,799 files / 2,191,924,870 bytes, including the same-image structural evidence. Full original35 qualification and default promotion remain pending.

The Saved-message successor `0a6a923c3694b8473f34eb47973e4e3a91c62098f8ec42f1f375b068931486b3` changes one HIA diagnostic function and the client message-name table, preserving all other 4,194 function bodies and the complete 67-source/14-client inverse. Fifty fresh cold processes build the image. The unchanged original Saved24 population now passes **18/24**: all six output-mutation messages match exactly, and all 24 Owner checks and fresh-process wire replays pass. Six output-alias entries remain failing, so the original full comparison still exits 1. See the [source delta](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_SAVED_MESSAGES_SOURCE_V6.json), [original comparison](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_SAVED24_MESSAGES_V6.json) and [actual execution](docs/qualification/r46_current_native_snapshot_v1/F64_NORMALIZATION_SAVED24_MESSAGES_REPORT_V6.json). Its [portable entry](tools/current_runtime/f64_normalization_saved_messages_r46_v1/README.md) is published in [08d2438](https://github.com/TrillionniumFoundation/HeptaTorch/commit/08d24386004824ef82ee2fc575f6206f11f26cce): **107 files / 19,268,228 bytes**. Public source reconstruction, all fifty cold processes and all 53 exact products were verified; the public original Saved24 comparison reproduces the same 18/24 result and exit1. The evidence restorer materialized all 2,244 recorded files / 172,744,425 bytes.

On this same public `0a6a923c` image, the unchanged original **Saved204 (168 Torch cases + 36 protocol controls)** and **messages42** now pass. Saved204 keeps the original client57, full lifetime/Owner/replay checks and 24 failed57 raw/base-pointer rollbacks. Messages42 uses the current client14: 42 fresh replays, 168 Owner audits and 5,460 compared fields with zero differences. Original clients, CPU settings and predicates are recorded separately in the [compatibility handoff](docs/qualification/r46_current_native_snapshot_v1/SOURCE6_SAVED_COMPATIBILITY_HANDOFF.json), [Saved204 actual report](docs/qualification/r46_current_native_snapshot_v1/SOURCE6_SAVED204_ACTUAL.json) and [messages42 actual report](docs/qualification/r46_current_native_snapshot_v1/SOURCE6_MESSAGES42_ACTUAL.json). Saved24 remains 18/24.

The [complete Saved compatibility extension](tools/current_runtime/f64_saved_compatibility_r46_v1/README.md) is published in [a08eb92](https://github.com/TrillionniumFoundation/HeptaTorch/commit/a08eb92fb9915482c2d0900cdc2eb1ed18bcce34): **72 files / 14,388,836 bytes**. Its public entry actually executes the original Saved204 and messages42, reconstructs the complete source ancestry and reuses all 53 verified cold products. It restores 227 historical inputs from the existing partial-backward package. The evidence entry restored all 11,371 files / 316,666,725 bytes; no compiler, linker or native ELF payload is duplicated. See the [public handoff](docs/qualification/r46_current_native_snapshot_v1/SOURCE6_SAVED_COMPATIBILITY_PUBLIC_HANDOFF.json).

The independent [factory functional handoff](docs/qualification/r46_current_native_snapshot_v1/FACTORY13_FUNCTIONAL_HANDOFF_V2.json) executes the original six distinct legal inputs and seven observer slots on each of 18c and 41d3: 28 native processes, 28 full replays, 424 frames and 664 Owner reads. “Factory13” names thirteen source roots. The four original source gates on each image still reject the historical 3,950-function identity; their full source admission remains open. The [public evidence package](tools/current_runtime/factory13_legal_inputs_r46_v1/README.md) is published in [2577bc5](https://github.com/TrillionniumFoundation/HeptaTorch/commit/2577bc54e7d4d7c12924280e0bc9d6763f702be5): **89 files / 38,716,328 bytes**. Its actual materializer restored 2,406 files / 570,871,847 bytes and all modes. All eight original source-admission failures, partial source analysis and its stop boundary remain in the capsule. Historical external Torch provenance remains in the original custody lists. The public entry restores evidence bytes without rerunning a native runtime or source-domain VM.


### Checkpoint assignment through native ownership

[Module state assignment](tools/current_runtime/module_state_assign_r46_v1/README.md) is published in [c5fa815](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c5fa815d9756643da88a5c691f6559dabd60dd74): **70 files / 5,545,569 bytes**. Two complete client methods implement `load_state_dict(assign=True)` using the existing HIA Parameter detach, gradient-flag and release interfaces. The native source6 image remains `0a6a923c`; all fourteen client files and both methods have complete byte/mode inverses.

Ordinary checkpoint Tensors become native Parameter aliases sharing Storage and Version, with `requires_grad` taken from the target parameter. Existing checkpoint Parameters and buffer objects retain their identities. Recursive loading preserves strict errors, earlier successful updates, hooks, metadata and extra state.

The unchanged fixed public comparison passes **80 assignment scenarios (64 expected returns and 16 expected errors) + 4 ownership probes**. A separately frozen **8/8 post-assignment backward and existing-gradient scenarios** also passes through the public entry. Comparison covers exact value bytes, metadata, identities, version/gradient effects and error text. The two public groups retain 528 and 56 full Owner reads, and 50,899 and 7,640 fresh replay frames respectively. The original 0/80 baseline is archived. See the [qualification](tools/current_runtime/module_state_assign_r46_v1/QUALIFICATION.json), [whole source proof](tools/current_runtime/module_state_assign_r46_v1/SOURCE_PROOF.json) and [publication handoff](docs/qualification/r46_current_native_snapshot_v1/MODULE_STATE_ASSIGN_HANDOFF.json).

This ordinary CPU F32/F64 scope uses the existing explicit `Tensor.release` / `TensorSession.close` lifetime model. Lazy/meta state, device conversion, Tensor subclasses, swap mode and the full module contract remain separate qualification work.

### Tensor normalization methods

[Tensor.softmax and Tensor.log_softmax](tools/current_runtime/tensor_normalization_methods_r46_v1/README.md) are published in [ff8bb470](https://github.com/TrillionniumFoundation/HeptaTorch/commit/ff8bb470989adec69941aa3baa9f95782f5fda9d): **33 files / 2,448,583 bytes**. Two complete methods call the existing HIA normalization entries. The native source6 image is unchanged; the whole client inverse preserves all other AST nodes and all 13 other files.

The original and public entries each pass the same **200/200** scenarios. All **1,536 numerical fields have zero difference** against actual Torch, and all 200 native cases pass full Owner cleanup and fresh complete-wire replay. The fixed population covers contiguous CPU F32/F64, ranks 0..4, explicit positive/negative axes, omitted/same dtype, gradients, no_grad, empty dimensions and invalid-axis errors. Cross-dtype conversion and the complete overload/layout/device contracts remain separate work. The complete 200-case missing-method baseline and first public missing-helper failure are retained; the latter stopped before any native case. Actual evidence restoration verifies 13,948 files / 52,677,191 bytes and original modes. See the [source proof](tools/current_runtime/tensor_normalization_methods_r46_v1/SOURCE_PROOF.json), [qualification](tools/current_runtime/tensor_normalization_methods_r46_v1/QUALIFICATION.json) and [handoff](docs/qualification/r46_current_native_snapshot_v1/TENSOR_NORMALIZATION_METHODS_HANDOFF.json).

### Published native Hardsigmoid inplace

The [complete native component](tools/current_runtime/hardsigmoid_inplace_r46_v1/README.md) is published in [7a25990b](https://github.com/TrillionniumFoundation/HeptaTorch/commit/7a25990bcf7640738e9f4be90e95c6c9ee451e63): **580 files / 113,330,376 bytes**, with the complete remote Git tree, file objects, sizes and modes checked. It implements F32/F64 `functional.hardsigmoid(..., inplace=True)` and `nn.Hardsigmoid(inplace=True)`, including tracked backward, shared versions, Saved lifetime and the fixed leaf/view refusal behavior.

The image `4f35983dd2950ea45eb3306043797018ad8e3d88cbe8e0092545560129668747` contains **4,211 functions / 52 units / 70 source files / 22,154 external calls**. Fifteen existing whole functions and sixteen new HIA helpers preserve the complete 67-source/14-client parent inverse, all old owners and ABIs, and all fourteen toolchain limits. The public source entry reconstructs all source bytes; 53 fresh cold processes reproduce the native image; the public original **208/208** comparison passes with complete Owner cleanup and fresh entire wire replay.

The same image also passes the original F32333, F32 normalization494, F64 normalization494+228, Complex2/35/56, training8, composition52, Saved204, messages42, F64338, original2130+14, identity16 and Copy36 groups. Their populations overlap and remain separately identified. The [qualification](tools/current_runtime/hardsigmoid_inplace_r46_v1/QUALIFICATION.json) and [publication summary](docs/qualification/r46_current_native_snapshot_v1/HARDSIGMOID_PUBLIC_SUMMARY.json) bind every original report and authority. Both evidence archives were actually restored: **108,670 recorded files / 2,179,879,021 bytes**, preserving the 0/208 and 95/208 baselines, intermediate build/behavior failures and the first public-entry failure.

### Published integrated Hardsigmoid, assignment and Tensor clients

The [client integration](tools/current_runtime/hardsigmoid_client_integration_r46_v1/README.md) is published in [f51de766](https://github.com/TrillionniumFoundation/HeptaTorch/commit/f51de766c2f8be44533dc09a895e495e912f3406): **83 files / 7,286,677 bytes**. It combines the complete Hardsigmoid client with `Module.load_state_dict(assign=True)` and `Tensor.softmax/log_softmax`, keeping the same native `4f35983d` image. Complete client14 inverse and both application orders preserve the original component bytes; twelve other Hardsigmoid client files stay unchanged.

The public entry actually reruns the fixed **methods200**, **assignment80 + ownership4**, and separate **postassignment8** groups. A separately bound original **Hardsigmoid208** run on this exact combined client also passes with all 208 Owner/replay checks. The methods group compares 1,536 numerical fields with maximum difference zero. The [integration summary](docs/qualification/r46_current_native_snapshot_v1/HARDSIGMOID_CLIENT_INTEGRATION_PUBLIC_SUMMARY.json) preserves the distinction between public-entry runs and the separate 208 run. Actual evidence restoration checked all **19,598 files / 221,514,972 bytes** and their modes.

The full-contract ledger remains **HOLD: 0/2,590 native, 0/688 derivative, 0/17 subsystem contracts admitted**. Original full35 admission, the six Saved24 output-alias entries and default runtime promotion remain open. Dtype conversion, LayerNorm and Hardswish are progressing through their independent qualification and cumulative integration.

### Current normalization and activation integration

The [published Hardswish combined repair](tools/current_runtime/normalization_hardswish_combined_repair_r46_v1/README.md) contains **161 files / 10,406,001 bytes**. Its `91c67ab8` image contains **4,328 functions, 64 units, 82 source files and 65 cold processes**. Fifteen old functions change and 31 are added; all 4,297 original owners, typed ABIs and fourteen compiler limits are preserved. The source archive was actually restored as **222 files / 36,881,073 bytes**, including complete base, numeric/cast donor and previous-combination source/client inverses.

On this one image, original Hardswish composition160 and mutation32 pass **160/160 and 32/32**; original Hardsigmoid160/32 also pass **160/160 and 32/32**. Every case completes Owner and fresh replay. Original plans, references, workers, tolerances, error comparisons and resource predicates are unchanged. The earlier 90/160 and 4/32 baseline, and later 150/160, 20/32 and 24/32 failures, remain in the published history.

The repair combines strict F32 Parameter leaf admission, two precise cross-dtype Saved source conditions and F32 LayerNorm affine rounding. A real bias tensor uses the existing complete integer-based `fmaf`; an absent bias keeps the original multiply then add. The tracked F32 main is refilled from the original input, weight and bias after the original graph nodes are created. This adds arithmetic work; original parent edges, Saved ownership, F64 affine and all backward functions remain intact.

The original333 and F32 normalization494 regressions separately pass on `91c67ab8`. The333 group retains its required original r44 atomic57 client14 and includes one original rank1 F64 dtype-refusal control. The494 group uses current client14: 28 configuration cases and 466 F32 sessions with full Owner and fresh replay. Client scopes are recorded separately. Original LayerNorm180, Copy36 and messages42 also pass on this exact image. LayerNorm180 completes all180 Owner/lifetime/fresh replays with zero semantic differences under the original tolerances; all197 raw-bit difference records remain. Earlier v5/v6 passes are not transferred.

The [v5 Saved repair](tools/current_runtime/normalization_activation_saved_repair_r46_v1/README.md) passes 150/160 and 32/32. The [v6 Parameter repair](tools/current_runtime/normalization_activation_parameter_repair_r46_v1/README.md) passes 160/160 and 32/32. Each separately passes original LayerNorm180, Copy36 and messages42. The v3 repair at 140/160 and 22/32 remains historical evidence.

Original Saved204 on combined-v4 failed during original52: **50/52**, with `float64-rank5` and `float64-rank64` failing. Preceding 26-case and 22-case phases passed; later phases were not executed. The failed full group is retained, and no Saved204 pass is assigned to v5, v6 or the current image. The existing stop on the F64 geometry/high-rank/VM route is respected. The ad4 original F64 regression72 remains **0/72 complete passes**, with its original evidence unchanged.

See the [current integration record](docs/qualification/r46_current_native_progress_v1.json), [combined summary](docs/qualification/r46_current_native_snapshot_v1/HARDSWISH_COMBINED_REPAIR_PUBLIC_SUMMARY.json), [v6 summary](docs/qualification/r46_current_native_snapshot_v1/COMBINED_PARAMETER_REPAIR_V6_PUBLIC_SUMMARY.json), [v5 summary](docs/qualification/r46_current_native_snapshot_v1/COMBINED_SAVED_REPAIR_V5_PUBLIC_SUMMARY.json) and [Saved204 failure](docs/qualification/r46_current_native_snapshot_v1/ORIGINAL_SAVED204_V4_FAILURE_SUMMARY.json). All fourteen limits remain fixed; the current image has 110,592 bytes below its 16,777,216-byte limit. Default promotion and full PyTorch contract qualification remain open.

### Remaining integration work

- Resolve the four remaining source33 admission failures and complete the original 35-group/16,365-case acceptance on one final image, including the original F64-view requirement. The corrected 18c source33 driver actually executes all33 stages and passes29; four original source/geometry admission failures remain. The [execution review](docs/qualification/r46_current_native_snapshot_v1/SOURCE33_DRIVER_EXECUTION_REVIEW.json) found that the original public192 stage created a context without entering it. The corrected complete run enters/exits that original context, restores all six modules, the import path and bytecode flag, and fully materializes the generator tuple. The [complete corrected report](docs/qualification/r46_current_native_snapshot_v1/SOURCE33_CORRECTED_EXECUTION.json) and [handoff](docs/qualification/r46_current_native_snapshot_v1/SOURCE33_CORRECTED_HANDOFF.json) preserve that full execution and the unchanged four failures. Two independent 47-process cold builds already produce the same image. The [fixed 35-group entry catalog](artifacts/current_runtime/original35_fixed_entry_contracts_r46_v1/README.md) preserves the original workers, case counts and predicates.
- Complete the remaining six Saved24 output-alias entries. The Float64 normalization and Saved-message portable packages are published with their exact source/image and rank/axis scopes.
- Qualify and promote a single default runtime after its original admission gates pass. Default-profile promotion remains pending.
- Complete the frozen PyTorch contracts for dtype/layout/device coverage, views and mutation, reverse/forward/higher-order AD, modules, optimizers, RNG, serialization, accelerators, distributed execution, compiler/export, data pipelines and platform integration.

The separate historical `f84698a4` image now has a completed 35-group/16,365-case recovery: 25 previously completed groups and 10 freshly executed tail groups. The original cancelled process and earlier failures remain recorded. Its [recovery handoff](docs/qualification/r46_current_native_snapshot_v1/ORIGINAL35_RECOVERY.json) applies to that image; 18c has its own corrected source33 result of29/33, with full35 and mandatory F64 native qualification still pending.

The production complete-contract registry remains **0/2,590 native declarations, 0/688 derivative declarations and 0/17 subsystem contracts**. `make acceptance-status` reports accounting; `make full-acceptance` retains HOLD until every full contract is independently qualified. The [current audit](docs/current-audit.md) and [complete-contract requirements](docs/full-contract-qualification.md) define those gates. The sections below preserve earlier source/image-specific qualification records.

## Separately qualified HIA leaf views, Selection, Copy, Saved diagnostics and SGD

This separately qualified cumulative HIA source contains **4,073 functions across 43 units**, combining the leaf-view and seed-operand repairs with Selection/group, owned Copy history, read-only Saved diagnostics, Clone validation, SGD and the internal axis-seed lifetime repair. The [reversible source package](tools/current_runtime/rankn_copy_owned_saved_seed_lifetime_r46_v1/README.md) reconstructs the exact 4,066-function predecessor, the first localized 4,073-function composition and the final lifetime-corrected source. Both source transformations retain complete function bodies and exact inverses.

The actual 15,556,608-byte executable is `4cd4d40ac4c5decbdf4bad00a5668012c1cd9e2deb2bbf46eb8bb679c188b96e`; its runtime source is `8c4edf3db9c821f5b31fa3911ac2a02325814f1e94849365a3e65b53134d01b0`. The fixed compiler executes all 43 units and the linker with complete process streams. There are 29,493 external calls, leaving 3,275 of the original 32,768 slots. All fourteen toolchain limits remain unchanged, and the complete source47 forward/reverse and typed SSA, CFG and call/return ABI checks pass.

On this same executable, **all original 103 Selection/group cases and controls pass**, including 44 exact Torch semantic/lifetime/query/wire cases, 43 protocols and 16 boundary controls. Independent readback covers 206 sessions, 5,370 frames and 777 complete owner snapshots. With the complete memory-format V3 client, **2,130 original cases plus 14 protocols pass**: 358,756 fields, 2,134 sessions and 145,518 frames. The cumulative 116 population retains **112/116 behavior, 116/116 lifetime and 116/116 exact replay**. The four original Node20 differences preserve their original error text.

The five [indexed evidence archives](tools/current_runtime/rankn_copy_owned_saved_seed_lifetime_r46_v1/QUALIFICATION.json) preserve 18,451 payload members: all three actual source generations, every final cold object, link request, executable, compiler stream, original regression observation and process receipt. Every archived payload was compared with its original bytes and mode. Ninety-four duplicate forward/reverse source files map individually to byte-and-mode-identical archived originals. The oversized first transport archive and an initial supplementary snapshot-count failure remain recorded; no final cold binary was excluded.

The [4,066-function baseline](artifacts/current_runtime/leaf_view_selection_copy_sgd_r46_v1/README.md), [its complete two-cold evidence](artifacts/current_runtime/leaf_view_selection_copy_sgd_r46_v1/complete/INDEX.json), and [the independent one-function seed repair](tools/current_runtime/f64_axis_seed_lifetime_r46_v1/README.md) retain their own source, image and regression identities. The [public memory-format client](tools/current_runtime/public_memory_format_r45_v3/README.md) and [its complete history](artifacts/current_runtime/public_memory_format_r45_v3/complete/INDEX.json) remain available. The new public Copy/Saved diagnostic client has separate source and qualification records. Original35 common admission, default-profile promotion and complete PyTorch acceptance remain open gates.

## Original public F64 logical192 on the cumulative HIA runtime

The [current 4,073-function qualification](artifacts/current_runtime/original35_public192_4073_r46_v1/README.md) passes on source `8c4edf3db9c821f5b31fa3911ac2a02325814f1e94849365a3e65b53134d01b0` and image `4cd4d40ac4c5decbdf4bad00a5668012c1cd9e2deb2bbf46eb8bb679c188b96e`: **all 192 original cases, 18 protocol controls, two actual OOM/retry controls and two exact-request leaf/view scope successors**. This is a fresh execution on the cumulative product. The original main code object and numerical methods remain unchanged. Complete readback covers 196 native children, 3,733 frames and 8,675 checks; an independent postcheck rereads all 14,811 inputs and their nine physical fields.

The signed-zero leaf reference passes the complete original wheel, installation and process predicates, including all 12,567 immutable installed members and 12 shared libraries. Both independent 43-unit cold builds are admitted with the exact 322-input census and byte-for-byte object, link-request and executable comparisons. The [current complete evidence archive](artifacts/current_runtime/original35_public192_4073_r46_v1/complete/INDEX.json) preserves 1,377 files and 397 directories, with an actual standalone restore comparing every original byte and mode. The 13,445 shared external inputs are individually pinned and reread before and after restoration.

The [preceding 4,066-function result](artifacts/current_runtime/original35_public192_r46_v1/README.md) and [its 1,439-file complete archive](artifacts/current_runtime/original35_public192_r46_v1/complete/INDEX.json) retain their own source, image and execution identities. The current wrapper has a complete 14-hunk inverse to that predecessor; the original qualifier's cold-input binding and scope dispatch also retain explicit whole-source inverses. Full original35 acceptance and default-profile promotion remain separate integration gates.

## Shared high-rank graphs and grad mode: qualified HIA composition

The [V30 HIA composition](tools/current_runtime/rankn_pair_semantics_joint_r43_v1/README.md)
closes the four live-leaf/shared-graph failures left by the V27v4 pair increment.
The frozen high-rank population now passes **62/62**, including **20/20 shared
graphs**, **16/16 layouts** and **16/16 backward-error cases**. The current public
fourteen-module client also passes the original **36 layout/graph comparisons**.

On the same cold-built image, the original numerical/protocol regression passes
**2,130 + 14**, with 358,756 numerical fields and all 194,354 raw frames rechecked.
The current public client passes **100 low-rank cases**, complete **7,010-frame
replay**, **12 negative controls**, **16 gradient-state cases**, **20 no-grad
cases**, **32 view/sibling cases**, **14 gradient-reference lifetime cases** and
the **38/34/3 interface suites**. A [portable qualifier](tools/current_runtime/rankn_pair_semantics_joint_r43_v1/qualify_public.py)
reproduces ten public populations from pinned Git source in a fresh control tree.

Eight existing HIA bodies change, preserving all other bodies, signatures,
owners and fourteen toolchain limits. Exact 47-file forward/reverse construction
and 43 fresh compiles plus one link produce **3,968 functions / 43 units /
32,189 external calls**, leaving 579 call slots. [Qualification](tools/current_runtime/rankn_pair_semantics_joint_r43_v1/QUALIFICATION.json)
retains the original refusal failures alongside the separately verified positive
populations. Mixed tracking, broader operation coverage, source33/original35
admission and default promotion remain active work.

HeptaTorch develops a HIA-native tensor, automatic differentiation and training runtime toward complete PyTorch compatibility. Tensor arithmetic, state updates, allocation and public command execution run in native HIA machine code. Python composes source, coordinates builds, drives independent validation and exposes the public native session through a standard-library client.

## Latest bounded CPU implementation

### Paired high-rank F64 multiplication and gradient reference lifetime

The [combined R43 increment](tools/current_runtime/f64_paired_joint_r43_v1/README.md) improves the frozen high-rank multiplication population from **6/16 to 16/16** with independent operands and shared-leaf aliases. Both the original client and the repaired live client match the unchanged actual-PyTorch observations, including output layout, two backward rounds, retained/held gradients, storage and versions. Paired no-grad/error controls pass **40/40** on each client; the existing no-grad20, state16 and error16 populations also pass.

The live client now balances native references on cached `.grad` reads, routes inspection queries correctly and preserves tracked-view/rank-N dispatch. **14/14 native reference-lifetime cases**, **32/32 live view/sibling cases**, **100/100 low-rank cases with all 7,010 frames replayed**, **12 negative controls**, and the **34/38/3 Python suites** pass on the same image. Four negative controls reproduce the old reference leak. The exact source producer preserves all fourteen limits and reproduces **3,968 functions / 43 units / 32,179 external calls** with complete inverses and 43 fresh compiles plus one link. [Qualification](tools/current_runtime/f64_paired_joint_r43_v1/QUALIFICATION.json) retains successes and historical failures separately. Mixed tracking and both-untracked high-rank multiplication, original full-gate admission and default promotion remain active work.

The same paired R43 image now has a separately preserved [original F64 view qualification](tools/current_runtime/f64_view_qualification_r43_v1/DELIVERY.md): **1,174/1,175 original sessions pass**, all **1,175 complete dictionaries replay exactly**, and the independent **19-slot protocol migration passes**. The single original packet-control failure remains recorded because it expects a refusal for supported Half/BF16 views. Strict reference custody was restored and rechecked; no new Torch execution or full-runtime promotion is inferred. The complete 17,654-path native evidence archive is included.

### Joint F64 gradient-mode, low-rank self-multiply and layout repair

The [R43 native semantic increment](tools/current_runtime/f64_semantics_joint_r43_v1/README.md) composes nine complete HIA repairs on the qualified R42 source. Its fixed low-rank matrix improves from **50/100 to 100/100**, covering ten arithmetic operations, ranks zero through four and both gradient modes. Exact replay reproduces all **7,010 frames**. The same cold-built image passes **12 rollback/refusal controls**, the existing **34 gradient-mode tests**, **35 gradient-assignment tests**, **three original arithmetic diagnostics**, **20 no-grad self-multiply cases**, **16 retained-state cases**, and **16 frozen actual-PyTorch backward-error cases**.

The composition preserves 3,956 unrelated complete bodies, all signatures, 42 unit owners, module dependencies and fourteen original limits. It uses 32,089 external calls and retains the checked high-rank layout/strided-seed and retained-root repairs. [Qualification and fresh raw evidence](tools/current_runtime/f64_semantics_joint_r43_v1/QUALIFICATION.json) bind the exact source and image. Paired high-rank multiplication, live tracked-view/sibling integration, the complete original gate and default promotion continue separately.

### Self-multiply output layout and strided backward seeds

The [HIA layout and seed increment](tools/current_runtime/rankn_mul_layout_r41_v4/README.md) completes all six self-multiply cases in the frozen 16-case actual-PyTorch population. Rank-5 and rank-64 outputs now preserve layout and match two backward rounds, including permuted seeds, retained gradients, held gradient objects, storage and absolute version counters. The full population remains **6/16**, with ten distinct-input/alias cases preserved as unsupported.

On the same cold-built image, **16/16 backward-error cases**, **2/2 original view-seed transitions**, **2/2 original leaf-seed transitions**, and **2,130 historical numerical cases plus 14 protocol controls** pass. The two historical self-multiply populations retain their original **14/16** outcomes because four old strided-seed refusal assertions now receive success; independent positive transition populations verify those exact requests. [Qualification](tools/current_runtime/rankn_mul_layout_r41_v4/QUALIFICATION.json) and complete raw archives preserve every result.

Six existing HIA bodies change against V25r2, including the retained-root repair. Complete 46-file forward/reverse construction and 42 cold compilations plus one link preserve all original limits; the resulting image uses 32,086 external calls. Further paired-multiply work, the complete original35 population and default-runtime promotion continue independently.

### Original F64 retained-root descriptor repair

The [retained-root HIA repair](tools/current_runtime/rankn_view_root_r41_v1/README.md) removes the final F64 view-self overwrite at descriptor byte offset 64. On the exact cold-built V25r2-derived image, the unchanged original F64 population improves from **285/1,175 to 1,174/1,175 passing native sessions**: all 889 descriptor/root-identity failures are resolved. All 1,124 original tensor cases, 44 owner-fault cases and three allocation controls pass. The run observes 55,508 frames and 391,712 checks; independent raw replay reproduces all 1,175 observation dictionaries exactly.

The one remaining original packet-control session retains its old Half/BF16 direct-view refusal assertion and fails on that now-supported input. Its original request, expectation and raw failure remain preserved for explicit protocol-transition qualification. The complete 46-file source inverse and 42-compile/one-link cold build preserve 3,964 unrelated HIA bodies and all original limits. This one-function delta uses 32,084 external calls and has a separate [qualification record](tools/current_runtime/rankn_view_root_r41_v1/QUALIFICATION.json). The full original 35-group gate and default-runtime promotion remain open.

### Native no-grad high-rank F64 self-multiplication

The [R42 no-grad self-multiply increment](tools/current_runtime/rankn_selfmul_nograd_r42_v1/README.md) adds native graph suppression for validated high-rank F64 self-multiplication. Its fixed **20-case** rational/ownership population improves from **0/20 to 20/20**, while the retained-gradient16, frozen backward-error16 and live-client35 gates pass on the same image.

The complete original wire population has **2,453 identical sessions and four preserved differences** at old unsupported-no-grad assertions. The [domain-extension qualifier](tools/current_runtime/rankn_selfmul_nograd_r42_v1/qualify_domain.py) retains the four original failures and verifies complete byte inverses for separately generated controllers: only that admission expectation changes, and **all 32 complete self-multiply cases pass** with the original numerical, error and lifetime checks retained. [Qualification and raw new-case evidence](tools/current_runtime/rankn_selfmul_nograd_r42_v1/QUALIFICATION.json) preserve both outcomes.

This cumulative native image keeps 3,965 functions and 42 units, with 32,087 external calls under the original 32,768 limit. Low-rank F64 arithmetic mode handling, live-view sibling admission and forward stride parity remain documented follow-ups. Default runtime promotion and all seventeen full-contract gates remain open.

### Retained-gradient state and public gradient-mode controls

The [R42 retained-gradient entry](tools/current_runtime/rankn_selfmul_grad_none_r42_v1/README.md) qualifies the cumulative native query fix with **16/16 new state cases**, **16/16 frozen backward-error cases**, and exact replay of **2,457 original native sessions / 228,140 request-response frame pairs**. The complete 36-phase V24 baseline was reproduced; all nine additional entry phases passed, including fresh compilation of both parent and candidate images. [Qualification and complete new-case evidence](tools/current_runtime/rankn_selfmul_grad_none_r42_v1/QUALIFICATION.json) bind the source inverse, native images and full populations.

The current Python client also exposes thread-local `no_grad`, `enable_grad`, `set_grad_enabled` and `is_grad_enabled`, with native control-frame restoration and tracked fill routing. **35 gradient-interface tests and 34 gradient-mode tests pass** on the explicit candidate image. The frontend retains existing partition APIs and the gradient-mutation acknowledgement checks. All numerical and storage operations remain native HIA.

This increment changes one HIA function, retains 3,965 functions and 42 units, and uses 32,088 of the original 32,768 external-call slots. Full-project acceptance remains HOLD and the default runtime is unchanged.

### Cumulative backward-error gradient semantics

The [backward-error entry](tools/current_runtime/rankn_error_grad_r41_v2/README.md) passes all **39 supervised phases** through `make native-error-grad-v2-reproduce`. The sixteen frozen saved-version/freed-graph scenarios improve from 0/16 to 16/16, with 32 matched error events and all lifetime/wire checks passing. Seven complete source inverses, 42 cold compilations and one link retain every preceding F64, complex184, seed, leaf, historical2130/protocol14 and launcher population on the same image.

[Qualification](tools/current_runtime/rankn_error_grad_r41_v2/QUALIFICATION.json) records 3,613 unchanged accepted input identities and all 194,354 historical raw frames. The new HIA path preserves retained-gradient updates before a genuine backward error through the existing owner transaction; validated tracked-view fill and `grad = None` are included. Forward-layout compatibility and default-runtime promotion have independent ongoing qualification. Full acceptance retains all seventeen original gates.

### Earlier cumulative leaf self-multiplication and computed seeds

The [leaf self-multiply entry](tools/current_runtime/rankn_leaf_selfmul_r41_v1/README.md) passes all **36 supervised phases** through `make native-leaf-selfmul-reproduce`. Original leaf controls improve from 4/16 to 16/16 and computed seeds from 0/6 to 6/6, with every lifecycle and wire check passing. Six source inverses and 42 cold compilations retain all previous F64, complex184, seed and historical2130/protocol14 populations, the public example and six launcher controls. [Qualification](tools/current_runtime/rankn_leaf_selfmul_r41_v1/QUALIFICATION.json) records 3,226 unchanged accepted input identities. Full acceptance retains all seventeen original gates.

### Earlier cumulative tracked-view external seeds, F64 and complex runtime

The [tracked-view seed entry](tools/current_runtime/rankn_view_seed_r41_v1/README.md) passes all **32 supervised phases** through `make native-view-seed-reproduce`. Five complete source inverses, 42 cold compilations and one link precede all original F64 groups, complex184, tracked-leaf seed6, high-axis seed14, tracked-view seed6, historical2130/protocol14, the public example and six launcher checks.

[Qualification](tools/current_runtime/rankn_view_seed_r41_v1/QUALIFICATION.json) records all 2,802 unchanged input identities. Three literal edits to one validator admit valid tracked view seeds while preserving descriptor, ownership, Version, layout and finite-value checks. Six cases improve from 0/6 to 6/6 with gradient identities, lifecycle and replay passing. Image `d296a83d02a74b4d2bee424e1e274b7dfab0c48f54853763116e6ca56692b9e0` has 3,964 functions and 32,063 external calls, leaving 705. Use an absent directory selected by `HT_VIEW_SEED_OUTPUT`.

All seventeen full-project gates remain in force. Historical seed-domain failures and separate positive transition checks are retained.

### Earlier cumulative high-axis external seeds, F64 and complex runtime

The [high-axis seed entry](tools/current_runtime/rankn_seed_axes_r41_v1/README.md) has passed all **29 supervised phases** through the actual public Make target. It restores the full source chain, verifies four complete source inverses, cold-compiles 42 HIA units and checks one image against the original F64 populations, all 184 complex cases, tracked-leaf seed6, new high-axis seed14, historical2130/protocol14, the client example and launcher controls.

```sh
make native-seed-axes-reproduce
python3 build/rankn-seed-axes-r41/python.py build/rankn-seed-axes-r41/example.py
```

The output must be absent; `HT_SEED_AXES_OUTPUT` selects its path. [Qualification](tools/current_runtime/rankn_seed_axes_r41_v1/QUALIFICATION.json) records the exact products and all 2,609 unchanged accepted input identities. Two HIA function changes add fourteen instructions with no added calls or functions. The fourteen new exact-reference seed cases improve from 0/14 to 14/14; the image `62068229238768f420f3b1187e7a609fab9a8810a7ce68f836852375d9b93a53` retains 3,964 functions and 32,068 external calls, leaving 700.

The old six-case seed-domain observer remains unchanged and records **4 PASS / 2 FAIL** because two valid geometries are now admitted. Separate actual-PyTorch references verify those two positive behaviors. The [transition evidence](tools/current_runtime/rankn_seed_axes_r41_v1/evidence/domain-transition.json) preserves both original failures and the independent positive checks. All seventeen full-project acceptance gates remain in force.

### Earlier cumulative tracked leaf seeds, F64 and complex runtime

The [tracked leaf seed entry](tools/current_runtime/rankn_tracked_seed_r41_v1/README.md) restores the cumulative source, verifies each complete inverse, cold-compiles all 42 HIA units and qualifies one image through 26 supervised phases. The actual run passes the original F64 populations, all 184 complex cases, six tracked leaf seed cases, 2,130 historical numerical cases, 14 protocol controls, the public-client example and all six launcher checks.

```sh
make native-tracked-seed-reproduce
python3 build/rankn-tracked-seed-r41/python.py build/rankn-tracked-seed-r41/example.py
```

The output must be absent; `HT_TRACKED_SEED_OUTPUT` selects its path. [Qualification](tools/current_runtime/rankn_tracked_seed_r41_v1/QUALIFICATION.json) records the complete run and all 2,181 unchanged accepted input identities. The source contains 3,964 HIA functions; a whole-function placement change frees 696 calls, and the tracked seed admission adds three instructions with no calls. The final image `37354bc1e987780547c92b1375e9992e3415e3c4875da399c507b8ca5ae54f6a` uses 32,068 of the original 32,768 external calls, leaving 700.

### Earlier cumulative F64 and complex rank-N runtime

The [cumulative entry](tools/current_runtime/rankn_f64_complex_joint_r41_v1/README.md) cold-compiles 42 HIA units and runs F64 tracked views, gradients and self-multiplication together with all 184 original complex construction, alias and fill controls on one image. The actual complete Make invocation passes all 21 phases, including the original 2,130 numerical cases, 14 protocol controls, paired-client example and six launcher checks.

```sh
make native-f64-complex-reproduce
python3 build/rankn-f64-complex-r41/python.py build/rankn-f64-complex-r41/example.py
```

Use an absent output directory; `HT_F64_COMPLEX_OUTPUT` selects its path. The entry restores the exact native tools, source and thirteen-module client. [Qualification](tools/current_runtime/rankn_f64_complex_joint_r41_v1/QUALIFICATION.json) records the full run, unchanged accepted inputs, source/client inverses, launcher binding correction and retained failure history.

The native image is `6175edbbc16bd9dd038eb7016885ecc0057f894e2bd09616ab198692057f95df`. It contains 3,964 HIA functions, uses 32,764 of the original 32,768 external calls, and preserves every compiler/linker limit. The original seventeen full PyTorch acceptance gates retain their requirements.

### Earlier F64 rank-N tracked views, gradients and self-multiplication

The [F64 rank-N entry](tools/current_runtime/rankn_f64_entry_r41_v1/README.md)
restores the exact native toolchain, complete 3,964-function HIA source and
thirteen-module client. One command cold-compiles all 42 units, links the
image, runs the original 32 view and 8 multiview cases, 16 independent F64
cases, 6 strided-seed controls, 6 frozen-reference reduction cases, 16
self-multiplication controls, and the original 2,130 numerical cases with
14 protocol controls. It then runs a public-client example and all six
launcher controls.

```sh
make native-f64-rankn-reproduce
python3 build/rankn-f64-r41/python.py build/rankn-f64-r41/example.py
```

The output directory must be absent; choose a different path with
`HT_F64_RANKN_OUTPUT`. The entry restores the exact compiler and linker from
repository inputs, or accepts an explicitly supplied pair. Its launcher
verifies the complete paired client and image before running the user script.
The [qualification](tools/current_runtime/rankn_f64_tracked_r41_v1/QUALIFICATION.json)
binds all same-image populations, source inverses and original failure history.

The native image is
`47da824a07a5a22713c8370d521a9a284ec57f300f48c933985a0f67f8873960`.
The ELF has 32,747 external calls under the unchanged 32,768 limit. Native
F64 view propagation, logical-address seed admission, stride-sensitive
binary64 reduction, retained-gradient lifetime and real SavedVariable version
checks share this image. The [scope](tools/current_runtime/rankn_f64_tracked_r41_v1/README.md)
describes the supported rank, layout and graph domains. The seventeen full
PyTorch acceptance gates retain their complete requirements.

### Earlier 41-unit complex rank-N build and paired client

The [complex runtime entry](tools/current_runtime/complex_rankn_entry_r40_v1/README.md) restores the complete 3,941-function source, its thirteen-module client and both build helpers. One Make command cold-compiles all 41 units, links the image, runs all 32 original complex creation and refusal controls, and executes an ordinary public-client example through the installed launcher.

```sh
make native3941-complex-reproduce \
  HT3941_COMPLEX_COMPILER=/absolute/toolchain/stack-module-compiler \
  HT3941_COMPLEX_LINKER=/absolute/toolchain/stack-linker-session
```

The output defaults to `build/complex3941-r40`; choose an absent directory with `HT3941_COMPLEX_OUTPUT`. The output includes `python.py`, which checks the complete source-matched client and native image before running a user script. The [usage guide](tools/current_runtime/complex_rankn_entry_r40_v1/README.md#use-the-paired-client) shows how to import `heptatorch` and open a session through `heptatorch_runtime.open_session`.

The image is `90b6121074ad3fa688ff45764299b67eecb16d8b33a12dfad85bf6303474d6de`. The unchanged complex32 fixture requires eight exact Torch-reference comparisons, 712 fields, all 24 malformed/stale trials, native lifetime checks and complete saved-wire replay. The [execution record](tools/current_runtime/complex_rankn_entry_r40_v1/RESULTS.md) retains the actual Make command, native builds, raw protocol traffic and entry-refusal controls. These are bounded CPU entry qualifications; the [seventeen complete acceptance gates](compatibility/full-acceptance.json) retain their original requirements.

### Earlier 41-unit source-to-native sum entry

The [sum end-to-end entry](tools/current_runtime/sum_end_to_end_r40_v1/README.md) reconstructs the complete 3,941-function HIA runtime from the [offline 3,935-function source basis](tools/current_runtime/source_basis3935_r40_v1/README.md), rebuilds the thirteen-module frontend, cold-compiles all 41 units, links a new image and executes the original twelve arithmetic-node cases and all 32 frozen sum cases.

```sh
make native3941-sum-reproduce \
  HT3941_SUM_COMPILER=/absolute/toolchain/stack-module-compiler \
  HT3941_SUM_LINKER=/absolute/toolchain/stack-linker-session
```

This command first restores all 42 pinned basis source files, then runs the complete sum entry. Both output directories must be absent; their defaults are `build/source3935-r40` and `build/sum3941-r40`. Set `HT3935_SOURCE_OUTPUT` and `HT3941_SUM_OUTPUT` to select fresh locations. The [build guide](docs/current-runtime.md) records the required compiler and linker identities.

The [actual Make execution](tools/current_runtime/source_basis3935_r40_v1/RESULTS.md) passes every one of the entry's thirteen supervised phases, all 97 frontend decoder controls, all twelve arithmetic-node cases and all 32 sum cases. The arithmetic population compares 2,184 fields with 912 frames and 924 commands; the sum population compares 6,536 fields with 2,784 frames and 2,844 commands. Both populations pass native lifetime checks and complete saved-wire replay. All 41 compiler processes and the linker execute afresh, and all 45 expected products match exactly.

The resulting image is `695cfdacfecc845aa6abf46b0284ac89bc9efd48d6ff066d5de6c0aca13811c3`. The target has 40,494 blocks and 182,149 instructions and retains all fourteen original compiler/linker limits. Its 32,768 external relocations reach the existing limit. The separately bound [original 2,130-case sum-runtime regression](tools/current_runtime/sum_original2130_qualification_r40_v1/README.md) and [sum/view union regression](tools/current_runtime/sum_view_original2130_qualification_r40_v1/README.md) retain their own exact products, observations and scope.

The [full acceptance ledger](compatibility/full-acceptance.json) continues to track the seventeen full PyTorch rewrite gates. The command selects the explicit sum candidate and leaves the default runtime selection intact.

### Earlier 41-unit arithmetic-node entry

The [current end-to-end entry](tools/current_runtime/node12_end_to_end_r40_v1/README.md) reconstructs the complete 3,941-function HIA source from the pinned 3,935-function basis, including the arithmetic autograd node and physical-metadata query changes. One invocation verifies the source edits and inverses, builds the thirteen-module frontend, cold-compiles all 41 HIA units, links the native image and runs the original twelve arithmetic-node cases. The [recorded execution](tools/current_runtime/node12_end_to_end_r40_v1/evidence/entry-report.json) passes all eight supervised phases, all 97 frontend decoder controls and all twelve native cases, comparing 2,184 fields with 912 frames and 924 commands. Native lifetime checks and complete saved-wire replay also pass.

The resulting native image is `8f2cedd0ccc0ba50d188deaa60d8e209d7651beff557aa0a408a750578bfb5a9`. The execution creates 41 objects and one linked image, reproduces all 45 qualified products byte for byte and retains the fourteen original compiler and linker limits. Its measured 32,768 external relocations exactly reach the existing limit; further source changes must fit that capacity. [Four preflight controls](tools/current_runtime/node12_end_to_end_r40_v1/evidence/preflight-report.json) reject a changed input index, changed basis manifest, changed compiler byte and an existing output directory before compilation. The [results and invocation records](tools/current_runtime/node12_end_to_end_r40_v1/RESULTS.md) retain both failed attempts and the corrected successful executions.

This entry qualifies the stated CPU source, frontend and native checks. The [full acceptance ledger](compatibility/full-acceptance.json) continues to track the seventeen full PyTorch rewrite gates.

### Earlier Merged35 source build and status 12/13 frontend

The [Merged35 cold-build entry](tools/current_runtime/merged_peer_source_r39_v1/status12_13_cold_v1/README.md) builds the 3,889-function HIA source in 35 units and runs the original 2,130 numerical cases and 14 protocol controls with the current 13-module frontend. The recorded execution compares 358,756 fields and retains 2,134 native sessions, 145,518 frames and 2,114 complete saved-wire replays. It executes 35 module compilations and one link; the native image is `35d6005cf0163347e53801c0dbc48d45385846707aaae297c79f50c3c3ed558e`.

The Tensor frontend `bc480d9d33569df06dd7e748de18d72f34e0fb4ca78eff40d46c34ab9bcda338` maps the two scoped native failures to their Python `RuntimeError` behavior while preserving callback-safe warning delivery. The entry verifies both complete source edits and their inverse, stages only three changed files in the original indexed closure, and rechecks the completed source and result trees after the supervised child exits. See the [actual cold-run record](tools/current_runtime/merged_peer_source_r39_v1/status12_13_cold_v1/qualification_v1/qualification.json) and [build instructions](docs/current-runtime.md#merged35-with-the-current-status-1213-frontend). This is an explicit CPU candidate; the 17 full PyTorch rewrite gates remain open in the [acceptance ledger](compatibility/full-acceptance.json).

### Joint GELU/F64 runtime and current activation interfaces

The [current ELU/CELU/GELU implementation](tests/python_elu_celu_gelu_f32_v1/README.md) connects all three functional and Module interfaces to the current checkpoint and F64 L1 client. The original 2,944-case matrix passes on one combined HIA image, comparing 1,403,244 semantic fields and retaining 270,972 complete native frames. The same current client and image also pass 41 checkpoint controls, 14 native state cases, 16 Module regressions and 25 SGD regressions across 56 clean native sessions and 1,648 frames.

The [joint public build](tools/current_runtime/gelu_f64_joint_v1/README.md) combines the exact qualified GELU and F64 function bodies, then moves two complete functions to satisfy the original module capacities and dependency order. It cold-compiles all 31 units and reproduces the whole 3,858-function image `ca20155014c0d2001d93ee39c044925262618a7049c27691c1251ad6029acea7`. The actual ELF census counts 32,490 external relocations, leaving 278 under the unchanged limit. The same image separately passes all 482 F64 L1 cases, seven L1 boundary controls, 173 MSE cases and 64 frozen DAG cases under their original comparison policies.

The complete activation reference, failed historical executions and final executions are now public. The new history entry restores 70,767 original files and exactly replays 8,832 historical sessions and 812,916 frames. The separate current-client entry restores 24,016 files and rechecks 3,000 recorded native sessions and 272,620 frames, including its checkpoint/NN/SGD integration. Run `make gelu-f64-runtime` to rebuild the explicit image and `make test-elu-celu-gelu` to verify these records with fresh output paths. The full PyTorch compatibility contracts remain the original target.

### F64 L1 and exact scalar-broadcast gradients

The [F64 L1 implementation](tests/python_l1_f64_v1/README.md) extends `functional.l1_loss` and `nn.L1Loss` to native F64 weighted and unweighted `none`, `mean` and `sum` reductions. The fixed populations pass **266/266 original cases, 96/96 rounding cases, 96/96 scalar-shape cases and 24/24 layout cases**, plus **7/7 separate boundary controls**. The 482 numerical cases include twelve F32 regressions. The final L1 execution comprises 490 clean native sessions and 56,360 complete protocol frames. Finite values, infinities and signed zeros retain their exact word comparisons; the original NaN-class policy and all failed histories remain available.

The [HIA source delta and public cold-build entry](tools/current_runtime/f64_scalar_broadcast_vjp_v1/README.md) repair scalar broadcast VJP accumulation order, same-element-count/different-shape reduction, dense physical traversal and scalar-weight multiplication before reduction. The implementation follows the pinned kernel's actual AVX2 sum dispatch. It changes one existing HIA function and adds five helpers, retaining the complete 3,852-function source, 31 units and fourteen original limits. ROOT independently ran the public entry in a new directory and reproduced every object and the complete image byte for byte. The explicit native image is `7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a`.

The [same-image numerical regressions](tests/python_f64_broadcast_regression_v1/README.md) pass 173/173 strict weighted F64 MSE cases with the final twelve-module client and 64/64 DAG cases with their separately frozen eleven-module client and original comparison policy. They retain 237 complete native sessions and 31,751 frames. The [independent final-client integration](tests/python_l1_f64_v1/integration/README.md) uses ROOT's rebuilt image and passes 41 checkpoint controls, 14 native state observations, 16 Module regressions and 25 SGD regressions across 56 clean native sessions and 1,648 frames.

Run `make f64-l1-runtime` with a fresh `F64_L1_RUNTIME_OUTPUT` path to rebuild this explicit image. Run `make test-f64-l1` with a fresh `F64_L1_REGRESSION_OUTPUT` path to recheck the complete saved histories and retain the regression replay. F64 L1 inputs, targets and broadcast outputs support rank zero through four and at most 256 elements. The complete PyTorch contracts and existing default runtime retain their status.

### Public HIA source chain for GELU

The [recorded call-partition entry](tools/current_runtime/joint_call_partition_r36_v1/README.md) reconstructs the exact 31-unit parent from the public Joint3892 development source. It replays 62 fixed moves, preserves all 3,847 HIA function bodies, and recovers all 29 original core modules byte for byte. Three negative controls reject an existing output directory, changed move records and a changed parent manifest before candidate publication.

The [GELU source capsule](tools/current_runtime/gelu_onednn_f32_source_v3/README.md) then produces the exact qualified HIA source: four replaced functions, six additions and 3,843 complete existing bodies preserved. It corrects the oneDNN/ATen execution-path boundary that caused eight failures among the fixed 2,944 F32 ELU/CELU/GELU cases. The resulting native image passes all 2,944 cases, 1,403,244 fields and 270,972 complete protocol frames. A fresh 31-unit build and actual ELF relocation inspection bind that image to the source under the original fourteen limits.

ROOT replayed the complete public source chain and matched every resulting source file against the qualified candidate. The [verification record](tools/current_runtime/gelu_onednn_f32_source_v3.git-replay.json) links the original native evidence, source and whole-parent inverse checks, transport readback and retained first-entry failure. The subsequent [current-client activation entry](tests/python_elu_celu_gelu_f32_v1/README.md) supplies the complete frozen 2,944-case scientific archive, public native qualification command and current frontend integration. The [joint cold-build entry](tools/current_runtime/gelu_f64_joint_v1/README.md) also composes this source with the qualified F64 correction. The existing default image and all seventeen full-contract gate statuses retain their status.

### Checkpoint hooks and extra state

The [checkpoint implementation](tests/python_module_state_hooks_v1/README.md) adds the four public Module state hooks, extra state, and recursive subclass save/load behavior while retaining the native HIA state-copy operation. The fixed reference comparisons improve from 2/41 to 41/41 control observations and from 0/14 to 14/14 native F32/F64 observations. The final client, including the concurrent Mish/SELU additions, also passes 16/16 Module and 25/25 SGD regressions. Its 56 native sessions contain 1,648 complete protocol frames, all with clean termination. The [integration record](tests/python_module_state_hooks_v1/evidence/current-client.json) and [complete saved inputs and traces](tests/python_module_state_hooks_v1/evidence/current-client-records.tar.gz) bind that exact twelve-module client.

State export now retains successful earlier writes and callback-held aliases when a later hook or child raises, matching the recursive upstream contract. Native copying preserves destination objects, Storage/Version identity, existing gradients, and optimizer references. This frontend increment keeps the explicit native image and the seventeen complete subsystem contracts unchanged.

### Reproducible native development workspace

The [Joint3892 development entry](tools/current_runtime/joint3892_developer_v1/README.md) restores the complete 3,847-function HIA source, 31 compilation units, compiler, linker, frozen client, and build records in 52 files totaling 41,337,840 bytes. The historical packet expands to 2,237,663,503 bytes. Selective extraction verifies the complete original archive and manifest while avoiding that full disk expansion. A fresh cold build recompiles all 31 units and reproduces every object and the complete native image byte for byte under the fourteen original limits. Run `make joint3892-developer` with a fresh `JOINT3892_DEVELOPER_OUTPUT` path to build the explicit image; the existing default target is preserved.

### F32 Mish and SELU

The [Mish and SELU implementation](tools/current_runtime/nn_mish_selu752_f32_v1/README.md) adds `functional.mish`, `functional.selu`, `nn.Mish` and `nn.SELU` to the current client. The fixed 752-case comparison passes across 752 native sessions, 70,960 complete protocol frames and 366,352 fields. The reference records 720 returned operations and 32 expected exceptions. Default calls and explicit `inplace=False` use the native HIA forward kernels and saved-input backward graphs.

All twelve client modules match the qualified profile. The additions append 490 bytes to `_functional.py` and 798 bytes to `nn.py`, preserving the complete earlier definitions and the other ten modules. ROOT independently restored all 6,876 scientific originals (176,226,252 bytes), replayed the original saved histories, and checked the complete 266-input source/product set and all 66 native products. The image remains `aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f`. The [ROOT review](tools/current_runtime/nn_mish_selu752_f32_v1.git-replay.json) records this independent execution; the [Git readback](tools/current_runtime/nn_mish_selu752_f32_v1.git-transport-readback.json) verifies all 240 published files and six directory trees.

This qualification covers F32 calls with `inplace=False`. The seventeen complete subsystem contracts, default runtime, source33 and original35 retain their existing status.

### F32 HardSigmoid and HardSwish

The [HardSigmoid and HardSwish implementation](tools/current_runtime/nn_hard_activations1008_f32_v1/README.md) adds `functional.hardsigmoid`, `functional.hardswish`, `nn.Hardsigmoid` and `nn.Hardswish` to the current client. The fixed 1,008-case comparison passes across 1,008 native sessions, 93,808 complete protocol frames and 517,416 fields. The reference records 976 returned operations and 32 expected exceptions. Both default calls and explicit `inplace=False` use the existing native HIA forward kernels and saved-input backward graphs.

The two frontend additions preserve every earlier definition; all twelve modules match the qualified profile. ROOT independently restored all 9,152 scientific originals (219,998,188 bytes), reran the original saved-history comparisons and checked the complete 266-input source/product set and all 66 products. The native image remains `aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f`. The [ROOT review](tools/current_runtime/nn_hard_activations1008_f32_v1.git-replay.json) records that independent execution; the [Git readback](tools/current_runtime/nn_hard_activations1008_f32_v1.git-transport-readback.json) verifies all 262 published files and six directory trees.

This qualification covers F32 calls with `inplace=False`. The seventeen complete subsystem contracts, default runtime, source33 and original35 retain their existing status.

### F32 SiLU

The [SiLU implementation](tools/current_runtime/nn_silu_f32_v1/README.md) adds `functional.silu` and `nn.SiLU` to the current client. Both use the native HIA F32 forward kernel and saved-input backward graph. The frozen 376-case comparison passes across 376 native sessions, 35,480 complete protocol frames and 183,176 comparison fields. It covers default calls and explicit `inplace=False`, eighteen input layouts, computed parents, special floating-point values, module state, ownership, storage versions and three backward traversals. The reference records 360 returned operations and sixteen expected exceptions; eight export observations are counted separately.

All twelve client modules match the qualified profile. The change appends the SiLU definitions to two files and preserves every earlier definition and the other ten modules. The explicit native image remains `aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f`. ROOT independently restored all 6,604 scientific files (150,304,046 bytes), replayed the preserved failed baseline and passing final histories, and verified 266 source/product inputs and all 66 native products. The [ROOT review](tools/current_runtime/nn_silu_f32_v1.git-replay.json) records this execution; the [Git readback](tools/current_runtime/nn_silu_f32_v1.git-transport-readback.json) verifies all 246 published files and six directory trees.

This increment qualifies F32 SiLU with `inplace=False`. In-place mutation and other dtypes remain separate work. All seventeen complete subsystem contracts remain open; the default runtime and source33/original35 qualification are unchanged.

### Joint Abs, Softplus and LogSigmoid

The [joint Abs, Softplus and LogSigmoid implementation](tools/current_runtime/abs_softplus_logsigmoid_joint_v1/README.md) combines the F64 Abs repair, native F32 Softplus with beta/threshold parameters, and native F32 LogSigmoid in one HIA image. The fixed populations pass 294 Abs, 756 Softplus and 188 LogSigmoid cases. The complete same-image comparison passes 3,892 numerical/regression cases across 3,893 native sessions and 437,266 protocol frames, plus eleven separately counted mode controls across three sessions and 122 frames. Of the numerical cases, 3,729 use the final twelve-module client and 163 preserve their original eleven-module clients.

The current client now exposes functional `softplus` and `logsigmoid`, `nn.Softplus`, `nn.LogSigmoid` and the native `Tensor.expand` view entry. Its twelve modules exactly match the qualified profile. ROOT independently restored and checked all 96,765 scientific files (2,237,663,503 bytes), replayed the final population and ten preserved parent histories, and verified the complete 266-input source/product closure and all 66 products. The [ROOT review](tools/current_runtime/abs_softplus_logsigmoid_joint_v1.git-replay.json) records that independent saved-record execution; the [Git readback](tools/current_runtime/abs_softplus_logsigmoid_joint_v1.git-readback.json) binds the published bytes. The 4,114 historical case instances are retained separately from final coverage.

The source preserves all fourteen resource limits. This explicit image retains bounded CPU qualification; all seventeen complete subsystem contracts remain open.

### F32 Hardshrink and Softshrink

The [Hardshrink and Softshrink implementation](tools/current_runtime/nn_hardshrink_softshrink_v1/README.md) adds `functional.hardshrink`, `functional.softshrink`, `nn.Hardshrink` and `nn.Softshrink` to the current Python client. Both route directly to the existing native HIA F32 forward and backward kernels. The fixed 824-case PyTorch comparison covers default and explicit thresholds, numeric and rejected parameter types, special floating-point values, views, overlapping and empty inputs, computed parents and three backward traversals. All 824 cases pass across 824 native sessions, 84,990 complete protocol frames and 455,506 comparison fields; the reference records 682 returned operations and 142 expected exceptions. Five separate export observations are preserved.

The unchanged native image is `bccbaa130c8161b6d7e781a79c4c65cd8d6da1b730152693e3034c38d5b7653a`. ROOT independently restored and checked all 15,321 scientific originals (411,468,823 bytes), reproduced the preserved 0/824 baseline and 824/824 final comparisons, checked 225 source/product inputs and all 66 native products, and checked the 22,730 saved public-entry records (619,086,207 bytes). Only the two frontend files change; their complete earlier prefixes and the other ten modules remain byte-identical. See the [ROOT replay](tools/current_runtime/nn_hardshrink_softshrink_v1.git-replay.json) and [Git readback](tools/current_runtime/nn_hardshrink_softshrink_v1.git-readback.json). The bounded F32 qualification leaves all 17 full subsystem contracts open.

### Earlier Softsign, Tanhshrink and session-mode integration

The [Softsign, Tanhshrink and session-mode implementation](tools/current_runtime/nn_softsign_tanhshrink_session_mode_v1/README.md) adds F32 `softsign` and `tanhshrink`, their `nn` modules, and explicit per-session deterministic-algorithm and uninitialized-memory settings. Both activations pass all 188 fixed PyTorch comparison cases, including views, special floating-point values, repeated backward traversal and expected exceptions. The same explicit native image passes 1,830 numerical/regression cases across 1,831 sessions and 212,357 complete protocol frames, plus 11 separate native controls across three sessions and 122 frames. Of the numerical/regression cases, 1,667 use the final twelve-module client and 163 retain their original eleven-module clients. The exact source and product checks preserve all 14 resource limits. The public namespace retains each earlier failure and its unchanged comparison policy. The current frontend exports `L1Loss`, `Softsign` and `Tanhshrink`; source33, original35 and default-image qualification remain separate, and all 17 complete subsystem contracts remain open.

ROOT independently rechecked the complete saved-record entry and the final entry-record reader. All 437 published files (23,582,845 bytes), 18 direct trees and 454 namespace entries were read back and verified; see the [ROOT replay](tools/current_runtime/nn_softsign_tanhshrink_session_mode_v1.git-replay.json) and [full Git readback](tools/current_runtime/nn_softsign_tanhshrink_session_mode_v1.git-readback.json).

The [strict weighted F64 MSE implementation](tools/current_runtime/nn_weighted_mse_f64_l1_v1/README.md) extends functional `mse_loss` to native F64 weighted subtraction, square, multiplication and reduction, including broadcast and repeated backward traversal. The fixed 173-case population now passes exact finite, infinity and signed-zero word comparisons after five successive native corrections. Its combined F32 L1 image passes 1,329 cases across 1,330 sessions and 161,835 frames, including the separate nine-case diagnostic; 1,166 cases use the same current twelve-module client and 163 retain their frozen eleven-module clients. The public entry rechecks complete saved executions and retains every earlier failure. ROOT independently restored 27,751 scientific files and rechecked 3,033 historical/regression executions, then checked all 36,679 additional logical entry files by complete bytes and mode metadata. The implementation keeps all 14 resource limits; F64 inputs, targets and broadcast outputs are bounded to 256 elements and rank four. The 17 full subsystem contracts remain open.

The [F32 L1 loss implementation](tools/current_runtime/nn_l1_loss_v1/README.md) adds explicit functional `l1_loss` and `nn.L1Loss`, including weighted and unweighted reduction, broadcast, legacy arguments and native gradients. Its unchanged 410-case population improves from 0/410 and 371/410 to 410/410 after three HIA layout/autograd fixes. The qualified image passes 1,147 cases across 1,148 sessions and 138,308 recorded frames: 984 cases use the same current 12-module client, while 163 retain their original 11-module clients. ROOT independently restored 17,380 scientific originals and rechecked the saved execution records for all 1,967 historical/regression cases, preserving earlier failures, then verified 23,971 saved entry records by complete logical bytes and mode metadata. All 242 public files and 14 Git trees have complete readback checks. The implementation keeps all 14 resource limits and all 31 unit placements. F64 L1, complete dtype/device/AD and export behavior, and the 17 full subsystem contracts remain open.

The [weighted F32 and unweighted F64 MSE implementation](tools/current_runtime/nn_weighted_mse_loss_v1/README.md) extends the public functional loss interface with native weighted subtraction, square, multiplication and reduction, plus dedicated F64 broadcast/reduction/backward execution. Weighted F32 passes all 173 fixed cases; unweighted F64 passes all 93 under its frozen four-ULP finite-value policy. The qualified image covers 746 cases, 747 sessions and 86,056 recorded frames: 583 cases use the same current 12-module client, and 163 retain their original 11-module clients. All 339 public files (18,354,214 bytes) and 12 Git trees have full readback checks. ROOT independently restored and replayed 32,703 scientific originals, including the original failing histories, then verified 44,287 saved public-entry records by complete logical bytes and mode metadata. The source keeps all 14 limits and supplies 31 units, 32 recorded build processes and 66 products. Weighted F64, complete dtype/shape/AD coverage and all 17 full subsystem contracts remain open.

The [joint native axis/state-copy/MSE implementation](tools/current_runtime/axis_copy_mse_integration_v1/README.md) now combines F64 axis reductions, state-copy and F32 MSE in one HIA image. The same image passes 471 cases across 472 sessions and 54,103 recorded frames: 308 cases use the current 12-module client and 163 retain their six original 11-module clients. The live Tensor frontend now routes its bounded F64 sum/mean operations to this joint implementation; its exact inverse leaves every other Tensor method unchanged. ROOT independently restored and replayed the public package, fetched all 171 Git files (7,619,661 bytes), and recomputed all 15 Git tree identities. The package includes the complete source delta, 31 units, 32 recorded build tools, 66 cold products and all 14 unchanged limits. Qualification applies to the listed finite populations and explicit image; all 17 full subsystem contracts remain open.

The [bounded native MSE implementation](tools/current_runtime/nn_mse_loss_v1/README.md) now exposes functional `mse_loss` and `nn.MSELoss` with unweighted F32 `none`/`mean`/`sum`, native broadcast and supported gradients. Its unchanged 93-case population improves from 0/93 and 87/93 to 93/93 with 28,035 field comparisons; the six transpose-gradient failures are repaired by one HIA incoming-layout function. That frontend increment preserved state loading and all other existing ASTs while changing only the two MSE frontend files. ROOT verified all 144 public Git files and independently restored/replayed 465 historical/current cases, 466 sessions and 40,237 frames. Those historical populations retain their separately identified images; the fused image has its own qualification. This earlier unweighted package retains its original scope; the bounded weighted extension is qualified above. Complete dtype/shape/AD compatibility and all 17 full subsystem contracts remain open.

The [bounded F64 axis-reduction implementation](tools/current_runtime/f64_axis_reduction_ad_v1/README.md) now includes native `sum`/`mean` axis, tuple and `keepdim` execution and their supported graph gradients. Its fixed 122-case/178-variant population passes 122 cases and 59,853 comparisons under the explicitly corrected policy; the original 121/122 result and case-093 declaration error remain separate. The same recorded image passes all 163 necessary regressions. ROOT independently fetched every one of the 442 public files (69,630,734 bytes), reconstructed the namespace identity, reproduced 895 historical/regression sessions and 110,929 frames, and verified all 35,488 public-entry records. The package preserves 26 changed HIA function bodies, nine helpers, complete inverses, 31 units, 32 recorded tools and 66 cold products while retaining all 14 limits. The later joint integration above supplies the live F64 reduction route. The default runtime image remains unchanged, while broader graphs, layouts, dtypes, devices and complete PyTorch contracts remain open.

The [current-client state-loading records](tools/current_runtime/load_state_dict_current12_records_v1/README.md) now retain the complete inputs, outputs, controllers, and source/cold materialization used by the preceding `load_state_dict` replay. ROOT fetched all 54 public Git files in full, recomputed their blob and namespace identities, and independently restored 5,332 files (622,510,060 bytes), 1,562 directories, and 10 explicitly mapped links. Every restored original was compared by full bytes, mode, and physical identity against the retained source. This increment completes record custody; it adds no numerical qualification and changes neither the runtime default nor the 17 full-rewrite gates.

`Module.load_state_dict` now uses a bounded native HIA state-copy operation for ordinary parameters and persistent buffers. It preserves destination handles, Storage/Version identity, existing gradients and optimizer references, handles strict/non-strict key reporting and scalar checkpoint compatibility, and retains successful earlier copies when a later key fails. The final fixed74 population passes74/74 with22003 exact fields;18 native boundary cases pass182 checks, and cross-session rejection sends no copy command. ROOT independently reconstructs286 Git files and replays260 historical sessions/34219 frames, then verifies the complete current12-module client on93 cases/94 sessions/11876 frames. Only two Python modules change; all previous ASTs and ten other modules remain unchanged. [Native implementation and complete history](tools/current_runtime/load_state_dict_v1/README.md); [current-client composition and replay](tools/current_runtime/load_state_dict_current12_v1/README.md). The scoped copy accepts same-session, equal-shape F32/F64 tensors of rank0–4 and at most256 elements with a contiguous leaf destination. Checkpoint formats, hooks, casts/devices, assign=True and public copy autograd remain open; the default runtime and all17 full acceptance gates retain their previous status.

Tensor metadata now includes `ndimension`, `nelement`, `element_size`, `nbytes`, floating-point/complex predicates and the corresponding top-level queries. The fixed66-case population improves0/66→66/66 with9010 exact fields across six public dtypes, empty/strided/overlapping views and ordinary grad descriptors. ROOT reconstructs34 new Git files, fully verifies126 immutable dependency files and replays132 sessions/4152 frames from1247 originals. The shared native products are checked byte-for-byte, and all previous ASTs plus nine other binding modules remain unchanged. [Implementation and complete replay](tools/current_runtime/python_tensor_metadata_v1/README.md). All17 broad acceptance gates remain open.

The public unary API now provides `abs`, `absolute`, Python `abs(Tensor)`, `square` and `reciprocal` through the existing HIA kernels. Its fixed90-case no-AD F32/F64 population passes90/90 after the abs routing correction; the original0/90 and first70/90 populations are retained with unchanged tests and reference. ROOT rebuilt all126 Git files and independently replayed270 sessions/9900 frames from2434 originals, including exact values, layout, storage/version/lifetime and complete three-file AST inverses. [Implementation and complete replay](tools/current_runtime/python_unary_defaults_v1/README.md). General unary/AD/backend coverage and all17 broad acceptance gates remain open.

A source-only HIA capacity partition now moves22 complete functions while retaining all3,829 function bodies and the aggregate6120 runtime byte-for-byte. The fixed checker admits the new31-unit import/signature graph with32,504 external-call records (264 free),360 instruction slots free in unit03 and20 signature slots free in unit18. ROOT reconstructs all30 published files, restores221 complete originals and independently reproduces all35 materialized source/build/inspector files plus both original cyclic-import failures. [Complete capacity source and replay entry](tools/current_runtime/fusion6120_capacity22_source_v1/README.md). All14 limits, current live bindings and the default image remain unchanged. Unit00 still has only53 instruction slots and unit04 has no signature headroom; cold object/link/image/stack checks are required on the eventual semantic candidate.

Tensor.T and Tensor.mT now dispatch to native views, and t() reports the upstream RuntimeError for ranks above two. The fixed no-AD F32/F64/C64/C128 rank0–4 population improves from8/84 to84/84 with11,568 exact compared fields for values, layouts, aliases, versions, lifetime, identity and semantic warnings. ROOT independently reconstructs all101 Git files, restores1,582 complete originals and replays168 sessions/5,446 frames, retaining the entire old76-failure population. Only the documented Tensor additions and t() rejection change; all other11 current client modules remain byte-identical. [Complete source and replay capsule](tools/current_runtime/python_transpose_properties_v1/README.md). The reused ba739c95 image, broader AD/dtype/rank/device contracts and all17 full acceptance gates retain their stated scope.

**F64 Linear and complex reshape now share one fully recorded bounded image.** The [178-file fusion capsule](tools/current_runtime/nn_linear_complex_fusion_v1) composes the F64 Linear/runtime source with the native two-lane complex reshape copy: two existing bodies change, one helper is added, and 3,826 existing bodies remain byte-identical. Image `791dffd6` has **519 fixed sessions / 35,752 frames** across Linear, shape modules, complex reshape, F64 DAG/reductions, RNG successor, component constants/views and fill controls. ROOT reconstructed every complete Git object from 60 preserved SDK batches, independently verified the full namespace tree, regenerated all 31 units, checked 66 cold products/32 tool records and the full linker request, reinspected all 31 object stacks, and replayed all 519 sessions. All 14 resource limits and original case policies are unchanged. The recorded client is the fixed 11-module `nn82cb` profile; current hooks and axis APIs remain intact in main and do not inherit its native-test identity. Missing older records remain explicit. Full acceptance stays **HOLD** and no default runtime is promoted.

**Dimension movement APIs are active in the current client.** `Tensor.movedim`, `moveaxis`, `swapdims`, `swapaxes` and their four functional entry points dispatch through existing HIA permutation/transpose operations. The [complete 110-file capsule](tools/current_runtime/python_dimension_moves_v1) preserves the old 0/168 baseline and the new **168/168** fixed comparison, including **18,448 exact fields**, raw values, layout, alias/version and lifecycle behavior. ROOT restored all 3,023 original files and replayed both populations: **336 sessions / 8,544 frames**, with both historical comparison reports reproduced byte-for-byte. Only `_tensor.py`, `_functional.py` and `__init__.py` are composed into the current 12-module client; F64 Linear and local hooks remain unchanged, and the 27 ordinary hook checks pass on this composition. The historical native captures used the original `b196ecc5` nn snapshot; they are not relabelled as current hooks captures. The tested domain is no-AD F32/F64/C64/C128, rank 0–4. Complete view/frontend/AD coverage remains open and full acceptance remains **HOLD**.

**Local eager Module forward hooks are implemented.** `register_forward_pre_hook` and `register_forward_hook` now support ordering/prepend, keyword arguments, argument/output replacement, weak removable/context-managed handles and `always_call` exception behavior. The [33-file source and behavior capsule](tools/current_runtime/module_forward_hooks_v1) retains complete fixed upstream sources/license, the previous client, a reversible producer and 27 frozen ordinary API cases. ROOT reconstructed every full Git blob and reran the public entry: all 27 cases and their original observations pass. These are source/API checks with child-process creation prohibited inside the probe; no new Torch/native/compiler qualification is claimed. Existing numerical dispatch, all unrelated Module methods and the other ten previous binding modules are unchanged. Global/backward/compiled hooks and full frontend parity remain open; full acceptance stays **HOLD**.

**Bounded CPU F64 Linear is now active in the Python client.** The [complete 213-file capsule](tools/current_runtime/nn_linear_f64_v1) contains the HIA source changes, all 31 modular units, recorded compiler/linker products, frozen fixtures and original protocol records for image `d0fe6862`. Native F64 uniform initialization, affine forward, bounded matrix-gradient contributions and bias-gradient layout preserve real Storage/Version ownership. ROOT reconstructed every complete Git blob, independently checked the namespace tree, regenerated the source, verified all 66 cold products and 32 tool records, and replayed all **576 historical sessions / 38,856 frames**. The current-image population contains **392 sessions / 31,806 frames**; four earlier failed F64 populations remain reproduced as failures. Only `_linear_uniform`, `_linear_parameter` and `Linear` change in the latest `nn.py`, preserving the existing Module, Sequential, Flatten and Unflatten APIs. A failed earlier ROOT replay ended with signal 9; the new successful offline replay and the explicitly missing older capture records remain separately identified in the [ROOT review](tools/current_runtime/nn_linear_f64_v1.git-replay.json). All 14 implementation limits are unchanged. Full PyTorch acceptance remains **HOLD**, and no default runtime is promoted.

Bounded F64 real/imag component views can now act as constant operands in the native F64 DAG while sharing the complex parent's Storage and Version. Saved-version failures, retained-gradient prefixes and private contribution reuse are checked without direct Version writes. The complete [component-constant capsule](tools/current_runtime/f64_component_constant_recovery_complete_v1) preserves the fixed 40-case comparison and five existing populations: 284 sessions / 23,844 complete frames on the identified cfad/a35d source/image. ROOT reconstructed all 585 Git files, regenerated the source, checked all 32 tools and 66 cold products, replayed every session and verified 1,959 surviving historical members. The earlier missing final-record population remains an explicit custody gap. This finite increment leaves the full PyTorch acceptance status at HOLD.

`Module.set_submodule` now supports nested replacement and optional creation under an existing parent, including strict existence checks. `register_module` now calls the instance's `add_module`, preserving subclass registration overrides, and `_get_name` exposes the class name. The [source-matched addition](tools/current_runtime/module_target_api_v1/README.md) includes the full fixed upstream source, exact before/after binding and observed API smoke results. All existing method bodies, other class-body nodes and the other ten binding modules remain unchanged; numerical execution continues through HIA.

Ordinary no-AD C64/C128 `reshape` now copies both raw component lanes when a view cannot represent the requested shape. The public `Tensor.unflatten`, `nn.Flatten` and `nn.Unflatten` bindings pass **113 fixed shape/API cases**, with **14 additional byte, alias, lifetime and rollback controls** on the same `ba739c95` image. ROOT independently reconstructed all 183 Git files, restored 4,095 complete originals, verified the source inverses and all 66 cold products, and replayed **480 sessions / 9,904 frames**, including the original failed populations. The native delta changes two bodies and adds one helper; 29 unit objects and all 14 limits remain exact. [Complete implementation and replay](tools/current_runtime/complex_reshape_v1/README.md) and [ROOT verification](tools/current_runtime/complex_reshape_v1.git-replay.json) preserve the earlier recorder failure and the explicitly unavailable older 14-case records. Complex AD and the complete subsystem contracts remain open.

`Module.apply` now supports recursive initialization callbacks, and `Identity` accepts unused constructor arguments. The [source-matched addition](tools/current_runtime/module_apply_identity_v1/README.md) preserves every existing method and the other ten binding modules. An ordinary API smoke check confirms postorder callback traversal, shared-child behavior, exception propagation and object identity. The native runtime and all 17 full subsystem gates remain unchanged.

The Python `nn.Sequential` container now supports indexed assignment/deletion, slice deletion/pop, insert/extend, addition/repetition and numeric-name filtering while preserving shared child identities and ordered forwarding. The fixed [112-case capsule](tools/current_runtime/nn_sequential_api_v1/README.md) compares complete observations against one retained installed-Torch capture: the old binding passes 11/112 and the new binding passes 112/112. ROOT restored 834 original files, reproduced both historical populations and verified all 15 Git blobs; all 35 other top-level AST nodes and the other ten binding modules remain unchanged. This is ordinary container behavior; tensor arithmetic continues in HIA. The native default and all 17 full subsystem gates remain unchanged.

The [complete F32 Linear companion](tools/current_runtime/nn_linear_f32_complete_v1/README.md) now preserves **all five original cold-build containers**, 3,203 complete input files and the same-image component/fill/DAG regressions. ROOT independently reconstructed all **733 Git blobs**, reproduced each compressed cold container byte-for-byte, checked 66 final products and 32 tool records, and replayed **537 historical sessions / 35,072 frames**. The original cold failure, five numerical/layout failure populations and two F64 diagnostic failures remain included. This evidence closes the historical F32 build-record gap; F64 Linear and the full subsystem contracts remain open.

Bounded F64 autograd now accepts all-element `sum()` and nonempty `mean()` inside the 16-node binary DAG. The fixed Fraction-reference population improves from **6/65 to 65/65**, with unchanged `1e-13` absolute/relative tolerances. The same `2cdb42d0` image also passes 64 existing DAG cases and 16 expected component-refusal controls. ROOT independently reconstructed all 310 Git blobs, regenerated all five changed/new function bodies, verified the complete cold products and replayed **210 historical sessions / 15,896 frames**. All original failures remain available. Empty mean, axis/tuple reductions, matmul/unary graph nodes and complex-component constants remain open. [Source, exact native records and public replay](tools/current_runtime/f64_reduction_dag_ad_v1/README.md).

Bounded CPU/F32 **`nn.Linear` and `functional.linear` now pass 42/42 fixed cases and 6,202 exact comparison nodes** on the `b35e31bd` image. Four HIA function bodies correct gradient layout/reservation, signed-zero first contribution and the rank-one bias graph; 3,800 other bodies and all 14 original limits remain exact. ROOT restored 2,614 originals, regenerated all 31 source units and replayed 278 historical sessions/18,911 frames. A separate replay of the final 44 sessions/3,029 frames validates the two new client files with the live Tensor, preserving component views and scalar fill. [Implementation and reproducible source entry](tools/current_runtime/nn_linear_f32_v1/README.md), [ROOT verification](tools/current_runtime/nn_linear_f32_v1.git-replay.json), and [live-client replay](tools/current_runtime/nn_linear_f32_current_bindings_replay.py) are included. Five earlier failed populations and two F64 diagnostics remain explicit; full cold-object archives are separately preserved, and the compact entry can build fresh complete products. The default runtime and complete subsystem gates remain unchanged.

The shared component/F64-DAG image now has independently reproduced evidence for **259 fixed native sessions/16,161 frames**: component properties, real/complex fill, lifecycle controls, the 64-case DAG population and 16 atomic component-constant refusals. ROOT reconstructed all **436 Git blobs**, restored 2,725 complete originals, checked the two-stage source reconstruction and all 66 cold products, then replayed every saved request and response. [The complete integration package](tools/current_runtime/complex_components_dag_integration_v1/README.md) and [ROOT review](tools/current_runtime/complex_components_dag_integration_v1.git-replay.json) preserve the exact historical `95136` image. Its separate Linear population remains 41/42; component constants, complete AD and full-image qualification remain open. This evidence increment preserves the live Python bindings and default runtime.

Public I64/Bool scalar `Tensor.fill_` is now connected to the existing native HIA storage and version operation: **106/106 fixed cases, 5,871 exact checks**. The original client records 6 PASS/100 FAIL on the same plan and remains preserved. ROOT restored all 3,215 complete originals, regenerated the client, and replayed **370 recorded sessions/10,534 frames**, including 158 retained component/float/complex sessions; no extra native or Torch execution is implied by those replays. All other client AST nodes and the original float/complex branches remain unchanged. See [the complete implementation and public replay](tools/current_runtime/python_integral_fill_v1/README.md) and [ROOT verification](tools/current_runtime/python_integral_fill_v1.git-replay.json). Tensor-valued fill, other mutation APIs and general AD remain open; the default runtime and all 17 complete subsystem gates are unchanged.

**Bounded F64 DAG autograd.** The [16-node binary DAG implementation](tools/current_runtime/f64_binary_dag16_ad_v1/README.md) adds an explicit dependency worklist for F64 add/sub/mul/div, including shared branches, same-parent contributions, tracked views, repeated backward and public handle-generation reuse. The frozen 64-case Fraction-reference population passed all 64 cases / 8,363 frames on the `b50229b6` image. The original depth-two population remains recorded as 43/44 because its `third_layer_refusal` assertion expects the old limit; independent deeper-graph cases verify the expanded behavior. Existing complex-fill comparisons passed 44 cases / 5,334 checks, and all 21 fill lifecycle controls passed. ROOT [verified all 242 Git files and the full public reproduction](tools/current_runtime/f64_binary_dag16_ad_v1.git-replay.json): 2,303 originals, 59 production files, all 66 cold products, 26 unchanged recompiled objects and all 237 historical sessions / 14,132 frames. Source inverses and all 14 producer limits hold. The original failed iterations and the interrupted reader's UNKNOWN terminal remain explicit. This is a separately pinned bounded CPU image; general AD, full-image integration and the 17 complete subsystem contracts remain **HOLD**.

**Shared-storage complex components and public scalar fill.** The [native component implementation](tools/current_runtime/complex_components_v1/README.md) provides bounded no-AD `Tensor.real` and `Tensor.imag` views for C64/C128, with shared Storage/Version, lane offsets, doubled strides and release-safe aliases. Its fixed 50 component cases plus 44 complex-fill and 21 lifecycle cases passed 115 native sessions / 4,383 frames; ROOT independently reconstructed all 608 publication files, 2,815 original files, 33 source products and 66 cold-build products, then replayed all 6,459 historical frames including preserved failures. The [composed public client](tools/current_runtime/python_real_components_v1/README.md) adds those two properties to the current scalar-fill client: 50 public component cases / 4,818 checks and 64 unchanged real-fill cases / 3,643 comparisons passed on the same `829b4c8a` image, with all 114 sessions / 4,283 frames replayed. The source and observer inverses preserve every other Tensor AST node and the other ten bindings. [ROOT verification](tools/current_runtime/complex_components_v1.git-replay.json) records complete readbacks and process evidence. This bounded result retains the default 3844/HTOPT067 profile and overall **HOLD**; complex AD, late component AD, arbitrary cross-dtype views and the complete mutation contract remain open.

**General `Module` assignment now handles registry priority, class-method names and invalid-update prefixes through one implementation.** [The source and standalone replay](tools/current_runtime/nn_module_assignment_v1/README.md) remove the ParameterDict-local workaround and restore the exact upstream `forward` placeholder behavior. All **41 new API cases plus six tensor cases pass (8,886 exact comparisons)**, together with **257 existing container API cases and eight Parameter tensor cases**. ROOT reconstructed all 18 Git files, restored 369 complete originals and replayed all 26 historical/current sessions and 2,358 frames, including both earlier failed candidates. Activation changes only `nn.py` and preserves the new F32/F64/complex fill binding. The qualified registration domain remains acyclic; global registration hooks, Buffer subclasses and arbitrary proxies remain open. [ROOT verification](tools/current_runtime/nn_module_assignment_v1.git-replay.json).

**Public F32/F64 scalar `Tensor.fill_` now uses the existing native HIA storage mutation path.** [The complete increment and independent replay](tools/current_runtime/python_real_fill_v1/README.md) pass all **64 frozen real cases (3,643 exact checks)** plus the **44 existing complex cases (5,334 checks)**. The initial five scalar-conversion failures remain reproducible. ROOT restored 1,638 originals and replayed all 172 historical/current sessions and 4,546 exact wire frames, including shared storage/version behavior, offsets/strides, empty views and special IEEE values. All 59 Git files were uploaded and read back completely. Activation changes only `Tensor.fill_`; the current ParameterList/ParameterDict binding, HIA source and native image remain unchanged. This qualifies the bounded no-AD real-scalar domain; int64/bool targets, tensor-valued fills, general AD and full mutation coverage remain open. [ROOT verification](tools/current_runtime/python_real_fill_v1.git-replay.json).

The [F64 capacity partition](tools/current_runtime/f64_dag_partition_v1/README.md) moves **21 complete existing functions** while preserving the 12,123,516-byte runtime and all 3,788 core bodies. ROOT independently reconstructed all 64 published blobs and ran the public source entry: 109 originals restored, 48 production/inverse files reproduced exactly, and the complete partition reversed. Unit 03 falls from 8,180 to 7,378 instructions under the unchanged 8,192 bound; all 14 original limits remain unchanged. The packet contains source/tools and recorded cold-build/numerical receipts; complete native products and raw numerical frames remain outside this source-only packet. This clears a concrete compilation-capacity obstacle for the next bounded DAG implementation. General F64 DAG behavior, the default runtime, and all 17 full-rewrite gates remain open. [ROOT verification](tools/current_runtime/f64_dag_partition_v1.git-replay.json).

**ParameterList and ParameterDict now register native Tensor parameters.** [The implementation and standalone replay](tools/current_runtime/nn_parameter_containers_v1/) cover indexing, slicing, Tensor-to-Parameter conversion, shared parameter state and gradients, ordered updates and the observable partial effects of invalid input. All **136 API cases and eight tensor cases match the single fixed PyTorch reference**, with 6,758 exact field comparisons and no differences. ROOT reconstructed all 24 Git files, restored 257 complete originals and replayed both recorded histories (16 sessions, 2,664 frames), including the initial 135/136 API failure. Activation changes only `nn.py`; the current complex fill and alpha/int64 bindings remain intact. The existing ten nn classes retain their exact ASTs. General Module assignment onto class-method names remains a separately tracked gap; the local ParameterDict repair does not close it. [ROOT's review record](tools/current_runtime/nn_parameter_containers_v1.git-replay.json) records the finite scope and unchanged default native.

**Complex in-place fill is implemented for the bounded no-AD C64/C128 domain.** [The HIA source, fixed reference and portable replay](tools/current_runtime/complex_fill_v1/) add paired-lane writes through shared storage and a single shared version increment, including empty views. All **44 fixed PyTorch cases and 21 ordinary boundary/lifecycle controls pass** on the `461d80c3…` native image built from `a3c330d6…`; the original 36 failed cases remain in the record. ROOT reconstructed all 295 Git files, verified the complete tree and replayed all 3,157 historical/current frames from 1,466 recovered originals. The live Python client now exposes `Tensor.fill_` for complex64/complex128, while every prior Python AST node and the current ModuleDict/alpha bindings remain unchanged. The supported target has rank 0–4 and at most 256 logical elements; cross-dtype views, complex AD, real-valued public fill and general in-place/out coverage remain open. [ROOT's integration record](tools/current_runtime/complex_fill_v1.git-replay.json) distinguishes recorded native execution from the new offline replay. The default native remains unchanged.

The [registered `ModuleDict` interface](tools/current_runtime/nn_module_dict_v1/) adds named child registration, mapping and iterable-pair updates, live key/item/value views, deletion, shared-child traversal and state dictionaries. It preserves successful update prefixes when a later item fails, and retains the existing acyclic registration domain. All **71 API + 8 Tensor cases** match the fixed Torch reference across **11,342 exact field comparisons**. Four length-callback controls preserve the upstream second `len()` call while building invalid-pair errors; the three failures of the first implementation remain in the history.

The final **21,911-byte `42640821` `nn.py`** keeps all nine old class ASTs unchanged. ROOT independently reconstructed all **42 Git files** and ran the public entry, restoring **614 originals / 8,323,067 bytes** and replaying **24 sessions / 1,384 frames**. A [separate current-client replay](tests/python_module_dict_current_client_replay.py) verifies all **474** current frames with the live alpha/int64 Tensor bindings and the new ModuleDict together. The [ROOT receipt](tools/current_runtime/nn_module_dict_v1.git-replay.json) records both executions, source inverses and retained failures. Tensor arithmetic and gradients continue to execute in HIA; the buffer-mutation probe uses existing native opcode 163 and does not add a public real `fill_` method.

The [F64 two-layer autograd implementation](tools/current_runtime/f64_binary_depth2_ad_v1/) closes the ModuleList chained-multiply failure. The fused `a3694c00` image now evaluates `(x * w1) * w2`, reduces the result and propagates both parent contributions with Saved checks, shared-parent accumulation, retained gradients and release handling. All **44 ordinary F64 cases** pass against an independent Fraction model, and all **50 API + 6 Tensor ModuleList observations** match the fixed Torch reference. The earlier 5-of-6 result on `617691f0` remains preserved in its original packet.

The same new image passes both fixed complex negation populations and all 14 view-lifecycle cases. These are **200 new actual sessions / 7,688 frames**, with **94 historical sessions / 1,333 frames** retained. ROOT independently reconstructed all **191 Git files** and ran the [public entry](tools/current_runtime/f64_binary_depth2_ad_v1/run.py): **2,919 originals / 231,977,115 bytes**, **62 deterministic source products**, **66 cold-build products**, and **294 sessions / 9,021 frames** verified. A separate exact **372-frame replay** also checks the current `8cefcdd0` Tensor, `d901ea57` functional bindings and `bf93f928` ModuleList together; the [ROOT receipt](tools/current_runtime/f64_binary_depth2_ad_v1.git-replay.json) records both executions.

This source changes three old HIA bodies and adds five helpers, preserving 29 complete source units and their corresponding objects. All 14 original limits remain fixed; unit03 has **8,180 / 8,192 instructions** and the linked image has **31,951 / 32,768 external calls**. Third-level F64 binary graphs and general DAG traversal remain open. The default stays **3844 / HTOPT067**; no complete subsystem gate is closed.

The [same-dtype complex view implementation](tools/current_runtime/complex_same_dtype_views_v1/) closes the **18 view-construction failures** retained by the negation packet. Bounded no-AD complex64/complex128 tensors now admit `transpose`, `permute` and `as_strided` with shared storage and version identity, including legal offset, gap, overlap and empty layouts. The new `879d5643` image passes all **64 fixed Torch cases**, **12 controls**, **2 real-gradient checks**, and **14 lifecycle cases**: **92 actual sessions / 2,750 complete frames**. The lifecycle checks include root/intermediate release and atomic refusal; successful complex in-place writes and complex autograd remain separate work.

Four complete HIA function bodies and one helper change; **3,776 old bodies** and all **14 resource limits** remain unchanged. ROOT independently rebuilt all **279 Git files**, recomputed their namespace tree, and ran the [public entry](tools/current_runtime/complex_same_dtype_views_v1/verify.py), restoring **1,925 originals / 250,332,937 bytes** and checking all **66 cold-build products**, source inverses and complete recorded traffic. The [independent receipt](tools/current_runtime/complex_same_dtype_views_v1.git-replay.json) preserves both the original rejected build and the successful successor. The default remains **3844 / HTOPT067** and all **17** full subsystem contracts remain HOLD.

The [complex Tensor negation implementation](tools/current_runtime/complex_neg_v1/) now supplies HIA `neg()` and unary `-` for bounded complex64/complex128 tensors. The `617691f0` image matches all **44 fixed Torch cases**, all **12 refusal/ownership controls**, and both real-gradient checks across **58 actual sessions / 1,648 frames**. Its vector and scalar paths preserve the measured signed-zero and NaN-word behavior. The expanded 64-case history on `617691f0` remains **46 pass / 18 view-construction failures**; the original NumPy and earlier Torch differences remain recoverable.

ROOT independently reconstructed all **413 Git files**, recomputed the complete namespace tree, and executed the [public entry](tools/current_runtime/complex_neg_v1/run.py): **3,472 originals / 353,559,813 bytes** restored, all three sets of 66 build products checked, and all five retained comparison histories reproduced. The [ROOT receipt](tools/current_runtime/complex_neg_v1.git-replay.json) records exit 0, both EOFs, complete output preservation and the exact whole-file `e533b08d` → `83fedb2d` Tensor change. The live ModuleList binding remains `bf93f928`. These source and client changes retain the **3844 / HTOPT067** default and all **17** full subsystem HOLD states.

The [registered `ModuleList` interface](tests/python_module_list_v1/) now provides ordered child registration, shared-child slices and concatenation, indexing, replacement, deletion with renumbering, append/extend/insert/pop, and the existing Module traversal and training state. The **50 fixed Torch API observations all match**. Native tensor-backed checks on `617691f0` match **5 of 6 cases** across **6 actual sessions / 313 complete frames**; the F64 two-layer chain is rejected at its second forward multiply on that historical image. The `a3694c00` successor above resolves this case and matches all six tensor observations. All old Module class bodies are unchanged, and the 19,755-byte `bf93f928` `nn.py` has a whole-file inverse. The [public entry](tests/python_module_list_v1/run.py) restores all 125 originals and verifies both recorded client compositions; the [ROOT replay receipt](tests/python_module_list_v1.git-replay.json) also records an exact 313-frame replay with the then-live `e533b08d` Tensor client. Tensor arithmetic and gradients remain in HIA; the full neural-network gate remains HOLD.

The [bounded alpha/int64 implementation](tests/python_tensor_alpha_int64_v1/) is now available with its complete source delta and retained execution history. The implementation adds unit real `alpha`, integral int64 `alpha`, and default int64 add/subtract/multiply routing. Its actual final `617691f0` execution matches **68 fixed Torch cases / 126 tensor observations / 1,590 checks**. An independent reconstruction of all **97 Git files** and the public entry restores **4,127 originals** and replays **489 sessions / 12,813 complete frames**, including the original incorrect status-7 assertion and the explicit status-2 successor. The [ROOT Git replay receipt](tests/python_tensor_alpha_int64_v1.git-replay.json) records the independently executed entry. The source-verified `8cefcdd0` Tensor and `d901ea57` functional bindings are now active in the Python client, with the negation methods and registered ModuleList preserved. The [binding integration receipt](tests/python_tensor_alpha_int64_v1.live-binding.json) records the exact two-file activation. Non-unit real alpha, general scalar/type promotion, `out`, `rounding_mode` and full overload parity remain open; the default runtime is unchanged.

The [named Tensor arithmetic methods](tests/python_tensor_named_arithmetic_v1/) add `Tensor.add`, `sub`, `mul`, `div` and `matmul` through their existing native functional routes. The final eleven-module `e533b08d` client preserves conjugation and every previous Tensor method. On the exact `4de6e917` image, it passes **10 selected value/gradient cases + 36 parameter controls**, with **11 sessions / 397 complete frames**. The eight binary cases match 30 previously recorded Torch tensors, all 166 values, 180 metadata fields and whole tensor byte strings; the two matmul cases use the existing exact integer coordinate/Jacobian reference. No new Torch run is claimed.

The complete 84-file change is independently reconstructed from Git responses. Its [public replay](tests/python_tensor_named_arithmetic_v1/replay.py) reproduces both retained client histories: **22 recorded sessions / 794 frames**, with every request and asserted observation recreated. The [independent Git replay receipt](tests/python_tensor_named_arithmetic_v1.git-replay.json) records this execution. The original named-method increment accepted `(self, other)`. The alpha/int64 successor above adds bounded keyword `alpha` support to add/subtract; `out`, `rounding_mode` and complete overload parity remain open.

The [eager complex conjugation increment](tools/current_runtime/complex_conj_physical_v1/) adds `Tensor.conj_physical()` and `heptatorch.conj_physical(input)`. For no-gradient C64/C128 tensors of rank 0 through 4 and at most 256 elements, HIA copies the real word and reverses the imaginary sign bit into independent storage. Signed zeros, infinities, subnormals and NaN payloads/signs are retained exactly. Existing admitted strided layouts are included; noncomplex inputs return the same live Tensor object.

The final `cd465e1c` source and `4de6e917` executable pass the recorded **64 numerical/identity + 16 boundary/lifetime cases**, with **1,964 complete frames and 2,720 exact field comparisons**, plus the original **640 + 32 + 32** scalar regressions. The initial command-only candidate's 48 failures and the original 704-run input-count failure are preserved. The 75-file public source packet reconstructs all 33 source/manifest products using the original basis and toolchain. A second independent cold build reproduces the exact executable with all 32 tools and 66 products verified in the [cold-build receipt](tools/current_runtime/complex_conj_physical_v1.primary-build.json). The separate complete native80 execution packet follows.

The [complete conjugation execution packet](tools/current_runtime/complex_conj_physical_native80_v1/) restores **3,831 original records / 68,379,020 bytes**, including all **80 native sessions / 1,964 frames** and the recovered original single Torch64 report. The independently reconstructed 159-file Git packet passes its public replay, with **2,720 exact field comparisons and zero differences**. Its optional native entry has also executed all 80 sessions successfully on the fixed `4de6e917` image with the recorded `3b7` client. The [independent Git replay receipt](tools/current_runtime/complex_conj_physical_native80_v1.git-replay.json) separates this fresh native execution from the offline replay and preserved reference. The historical original cold/80/704 traffic archive remains outside this packet; the new complete Primary native80 capture and recovered single reference report have their own full records.

```sh
python3 -I -S -B tools/current_runtime/complex_conj_physical_native80_v1/run.py --output /absolute/new/conj-replay
```

The [Python complex-scalar increment](tests/python_complex_scalars_v1/) exposes add/sub/mul/div for complex64/complex128 Tensors and Python integer, bool, float and complex scalars in either operand order. The final `e0c0f968` binding passes **576/576 frozen cases** on the `0468134f` HIA image below: 516 normal results and 60 exact expected exceptions. The original 704 scalar regressions also pass with this binding. The baseline matched 0/576; the first candidate matched 562/576, and all fourteen original reverse-add failures remain archived.

The independently executed reader checks 16,044 baseline/final native frame pairs, all literal words, handle lifetimes, input preservation and output survival after input release. Numerical comparisons retain the original four-ULP bound and exact signed-zero/infinity signs. The public packet restores every original and replays both failed and successful candidates; its optional native path runs the fixed 576 cases without recapturing Torch. Tensor arithmetic, reciprocal and multiplication execute in HIA. Tensor-pair evidence below retains its separately recorded binding identities.

The [complex Tensor pair successor](tools/current_runtime/complex_tensor_pair_source_v1/) implements native add, subtract, multiply and true division for F32/F64/C64/C128 Tensor operands when at least one operand is complex. The admitted domain is CPU, no autograd tracking, ranks 0 through 4, right-aligned broadcasting, and at most 256 nonempty output elements; empty results retain their existing geometry rules. Python selects kinds 257 through 260 only for complex Tensor pairs, preserving the old real Tensor ABI.

Its HIA source is **12,050,684 bytes**, SHA256 `39915600f15a22da53554ac003fcef0dd2200e5fa976172ea0dc0d9f4817beaf`; the separately compiled executable is **13,971,456 bytes**, SHA256 `0468134f6a0866760e8a155e1c727b567e9807fc1d0f89a4c00c3acf53f088a0`.

| Actual result on this successor | Result |
| --- | --- |
| Frozen Tensor-pair numerical matrix | 640/640; 14,816 components, 14,723 exact words; original four-ULP and signed-zero policy |
| Boundary and refusal matrix | 48/48; all 688 sessions cleanly exit, with 33,060 fully checked frames |
| Original scalar regressions | 640 + 32 forward + 32 reverse cases pass on the same executable |
| Same-frame result references | Both left/right controls pass with 24 complete frames |
| Public source recovery | All 33 source/manifest products reconstructed; original builder check-only passes |

The [complete pair execution packet](tools/current_runtime/complex_tensor_pair_verification_v1/) restores **20,578 original files / 481,800,605 bytes**, including the source, executables, fixed references, failed candidates and full native traffic. An independent checkout reconstructed all **462 published files** from complete Git responses and verified the exact directory tree before running the public entry. Its unchanged reader again passes **640 numerical + 48 boundary cases**, checks all **33,060 frames**, and reproduces all three derived result files byte for byte. This is an offline replay of the recorded `0fdc` binding and `0468134f` image; the separate newer scalar binding retains its own execution evidence. The [Git replay receipt](tools/current_runtime/complex_tensor_pair_verification_v1.git-replay.json) preserves the actual process result.

```sh
python3 -I -S -B tools/current_runtime/complex_tensor_pair_verification_v1/run.py --output /absolute/new/pair-replay
```

Finite division reuses the existing HIA fused arithmetic only inside its reviewed finite domain. The rank check now resolves valid same-frame handles before returning the required status 5 for rank greater than 4. The original 629/640 and 40/48 failures remain recorded. The [whole-function headroom package](tools/current_runtime/whole_function_headroom_v1/) preserves the 129-function repartition and all original compiler limits. These bounded results leave the default runtime and all full subsystem gates unchanged.

The [dense complex Tensor constructor](tools/current_runtime/complex_tensor_construction_v1/) adds complex64/complex128 construction at ranks 0 through 4 through the native owner protocol. Python literals, inferred complex64 values, explicit dtypes, from_bytes and zeros/ones/full produce HIA-owned Tensors. One complete HIA function changes: removing two scalar-only rank guards preserves its entire 9,327-byte validation suffix, the other 3,769 bodies and all 14 resource limits.

The construction source is **12,027,038 bytes**, SHA256 `902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65`; the executable is **13,950,976 bytes**, SHA256 `ff86bbe333432d374c66caf54db42d7d85a9a8f0e4a91e40d179979ffec8636d`.

| Actual result on this image | Result |
| --- | ---: |
| Construction cases and existing controls | 75 / 75 |
| Fixed Torch construction reference | 55 / 55 |
| IEEE640 plus forward32/reverse32, original bindings | 640 / 640 + 32 / 32 + 32 / 32 |
| The same matrices, new ten-file bindings | 640 / 640 + 32 / 32 + 32 / 32 |
| Independent source restoration and cold build | 12,215 originals; 32 real tools; 31 byte-identical objects |

The original parent run remains 22 PASS/53 FAIL. Exactly two old refusal expectations change from status 7 to5 using the complete original parent frames; all 55 construction inputs, the other 18 controls and the worker remain unchanged. The public packet retains the old observations, exact correction, source/binding inverses and complete recorded comparisons.

The live frontend also [fixes explicit `dtype=None` in zeros/ones](tests/python_factory_none_dtype_v1/). The corrected binding matches **44/44** fixed Torch cases, compared with **28/44** before the two-method change. The sixteen old differences are eight incorrect integer dtypes and eight TypeError observations with requires_grad=True. Independent readback checks all 88 native sessions, 488 frames, 484 metadata/value fields and 139,552 paired wire bytes. Raw value comparison is exact.

```sh
python3 -I -S -B tests/python_factory_none_dtype_v1/verify.py \\
  --output /absolute/path/to/new-factory-review
```

This portable reader restores all 740 original factory files and repeats the complete comparison from recorded traffic. It starts neither native code nor Torch. Complex Tensor arithmetic beyond the bounded successor documented above, complex autograd, arbitrary ranks/layouts/devices and complete API compatibility remain open. The public default remains **3844 / HTOPT067**; all **17 complete subsystem contracts** remain HOLD.

### IEEE complex-scalar predecessor

The [IEEE complex-scalar operation-order repair](tools/current_runtime/complex_ieee640_operation_order_v1/) fixes the 114 measured signed-zero and nonfinite differences in the frozen 640-case matrix. It changes one complete HIA function; the other 3,769 function bodies, the original multiply/forward-division branch and all 14 resource limits remain intact. Add/subtract preserve the reference's alpha-multiplication order, and reflected division takes the real-width reciprocal before complex multiplication.

The new complete source is `dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6`; the 13,950,976-byte executable is `4f7f605fa9299400c97b58803b7b21d1e29ac0c8ebcd289ed630f434bec2b1e0`. A fresh 31-unit cold build completed all 32 compiler/linker processes. Its 66 products and complete stack calculation were independently read back.

| Actual matrix on this image | Result |
| --- | ---: |
| Frozen IEEE complex-scalar cases | 640 / 640; 20,480 native frames |
| Existing forward and reflected complex cases | 32 / 32 + 32 / 32 |
| Selection cases and argument controls | 114 / 114 + 29 / 29 |
| Existing unary, layout, reduction, view and targeted regressions | 322 / 322 |
| Nested F64 view, release and backward cases | 24 / 24 |

The IEEE comparison keeps its pre-observation policy: exact component classes and finite/zero/infinity signs, with at most four ULPs for finite values. NaN words are retained; NaN sign and payload are outside this policy. Exactly 852 of 1,280 component words are bit-identical. The original 526-pass/114-fail execution and the rejected 22-failure negative-zero-alpha model remain recoverable.

The 61-file source publication contains 286 complete selected originals, whole function/unit/manifest inverses and the explicit binding between the frozen reference and the new native image. ROOT independently read every Git file and ran the public source/model entry from a fresh copy. To restore the packet and rerun the finite model:

```sh
python3 -I -S -B tools/current_runtime/complex_ieee640_operation_order_v1/verify.py \
  --output /absolute/path/to/new-ieee-source-review --restore --replay-model
```

The same entry accepts `--basis` and `--toolchain` for complete source reconstruction; its guide gives the pinned inputs. This source/model replay starts no native or Torch process. The actual native results in the table retain their separate execution records.

The [one-command public rebuild](tools/current_runtime/complex_ieee640_reproduce_v1/) reconstructs this IEEE source and executes the native640 matrix:

```sh
python3 -I -S -B tools/current_runtime/complex_ieee640_reproduce_v1/build.py \\
  --output /absolute/path/to/new-ieee640-build
```

An actual invocation completed all eight phases in 55.808478180 seconds: 840 committed input files, 32 compiler/linker processes, 31 matching object files, 66-product readback and 640/640 native cases. All 37 cold inputs remained bytewise and physically unchanged. The package supplies 648 frozen Torch capture files. Linux x86-64 and Python 3.11+ are required; installed Torch is unnecessary. The output directory must be new. `--build-only` stops after build and product checks.


The [whole-function capacity repartition](tools/current_runtime/whole_function_capacity_v1/) supplies this candidate's partition. After the arithmetic repair, external calls are 31,410 / 32,768 and the largest object is 806,672 / 1,048,576 bytes. Local limits constrain additions: unit01 has 8,191 / 8,192 instructions, unit07 has 2,555 / 2,560 blocks, and six units use all 256 signatures.

These predecessor results retain their own source and executable identities. The dense-construction successor above has separate build and execution records.

### Earlier complex-scalar implementation and live Python interface

The [native complex-scalar candidate](tools/current_runtime/complex_scalar_binary_source_v1/) adds HIA add, subtract, multiply and divide for an untracked F32/F64 Tensor and a matching-precision complex scalar, in either operand order. The live Python package now exposes `complex64` and `complex128`, preserves its previous 50 exports, and encodes these calls through the existing atomic native transport. Results, storage ownership and both component words come from the HIA image. Ordinary real inputs retain their existing dispatch.

The whole candidate source is `35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88`; the 13,946,880-byte executable is `2150572e4ce3d3daeb1cba162a2156373e93edba5e12889580b35672d4c056bc`. The 87-file source packet includes 20 complete function changes, five helpers, two unchanged whole-function moves and a public materializer. Independent materialization reproduces all 81 production source files byte for byte. All 14 original resource limits remain.

The [public 64-case execution and record reader](tests/python_complex_scalar_v1/) runs the frozen forward and reflected matrices with the ten live binding files. It checks exact input words and geometry, compares outputs with analytic fractions and frozen Torch observations, and binds 320 Tensor observations to the original 3,120 native frames. F32 absolute and relative tolerances are 3e-6; F64 tolerances are 1e-13.

| Recorded result on the complex-scalar candidate | Result |
| --- | ---: |
| Forward and reflected complex cases | 32 / 32 + 32 / 32 |
| Separate execution of the public 64-case entry | 64 / 64; 3,120 frames; 2,304 comparisons |
| Existing public selection cases and exception controls | 114 / 114 + 29 / 29 |
| Existing unary, layout, reduction, view, ordinary57 and targeted142 regressions | 322 / 322 |
| Nested F64 view/release/backward cases | 24 / 24 |
| Old real/AD binary cases and other rejection controls | 32 / 32 + 8 / 8 |

The original four complex-TypeError expectations remain unchanged and are recorded as FAIL on the successor, because the same four calls now succeed. Separate positive expectations verify those accepted calls. Complex arithmetic is currently confined to no-AD real tensors of rank 0 through 4 and scalar complex operands. The later dense-construction increment is documented above; general complex Tensor arithmetic, broadcasting, autograd, arbitrary IEEE-input compatibility and full API/device parity remain open. The public default remains **3844 / HTOPT067**, and all **17 complete subsystem contracts** remain HOLD.

### Nested F64 view foundation

The [nested F64 view candidate](tools/current_runtime/f64_nested_view_ad_v1/) closes the six recorded nested `select`, `narrow` and `unbind` failures. Three complete HIA function changes and one helper preserve parent-view gradient multiplicity, including overlapping parents. The new admission is confined to the strided-view entry; the unchanged unsupported reshape control still rejects. All 14 original resource limits remain in force. The full source is `6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7`, and the native image is `daf02cadac7fdfc2ccfa8568af2b443a2d67f8d2f40041bab9fb702793b7e4a0`.

The live Python package now exposes all three selection operations as Tensor methods and module functions. Its [public execution and independent comparison entry](tests/python_functional_selection_v1/) uses the exact ten published binding files, compares complete tensor words and metadata to the fixed Torch reference, and checks each argument error's exception class. Its complete 1,067-file execution archive preserves all 143 native sessions and 3,875 frames.

| Recorded qualification on the nested-view candidate | Result |
| --- | ---: |
| Public selection cases and exact exception-class controls | 114 / 114 + 29 / 29 |
| Additional nested-view cases and fixed Torch comparisons | 24 / 24; 1,644 comparisons |
| Existing unary, layout, reduction and view regressions | 226 / 226 |
| Integral empty-gradient queries and rank-N alias/lifetime checks | 26 / 26 + 6 / 6 |
| Existing functional binary cases and controls | 32 / 32 + 12 / 12 |

These are bounded CPU qualifications on the named image. Tracked nested F64 views remain limited to rank four and 256 logical elements per admitted view. The public default remains **3844 / HTOPT067**; source33, original35 and all **17 complete subsystem contracts** retain their separate acceptance requirements. The [ordinary unary Saved-failure trace](tools/current_runtime/unary57_saved_failure_trace_v1/) preserves the earlier image's two IEEE failure-prefix differences and the corrected preflight-before-seed explanation.

The [tracked-F64 clone/view release candidate](tools/f64_clone_view_public_release_v1/) fixes public release while live views and autograd edges retain a clone. It changes two HIA function bodies, preserves all original resource limits, and passes release34 **34/34**, focused20 **20/20**, flatten46 **46/46** and shape68 **68/68**. The [functional shape API integration](tests/python_functional_shapes_clone_v1/) also passes all **72 value/view/gradient cases and 18 argument probes** on this same candidate image, with 90 clean native sessions and complete retained traffic. Full source33/original35 admission and default promotion remain separate gates.

The preceding [isolated tracked-F64 reshape candidate](tools/f64_contiguous_leaf_reshape_v1/) adds native reshape aliases for contiguous owning F64 leaf/clone parents. Two independent 31-unit cold builds produce the same executable, and the unchanged flatten46 and shape68 suites pass on both. Its complete source/build/test archive retains the focused **19/20** result and unresolved clone-parent-release case. This candidate has its own source identity and does not change the default runtime or inherit earlier owner-proof admission.

The earlier **3951 F64 clone/dirty-view public candidate** passes **535 / 535 actual native cases** after seven source stages and two fresh 31-unit builds. Its [public reproduction entry](tools/current_runtime/f64_clone_dirty_public_v1/) retains all 4,992 execution originals. The [HIA implementation](tools/current_runtime/f64_clone_dirty_view_ad_v1/) separately preserves the failing parent baseline, whole-function inverses and sixteen source/build/test archives. The [original-format direct cold pair](tools/current_runtime/original35_ng3951_direct_v1/) also passes both original build readers and the complete canonical800 inverse, providing build records for the original35 continuation.

The current public build selects **3844 / HTOPT067**. Its single command has completed the full fresh 3838 → Saved-reference repair3840 → floating-cumprod3844 chain, including all three complete physical admissions and paired native builds. The same 3844 source and image also pass the frozen 90-case forward matrix, all 84 original leaf-view/Saved differentiation cases, the complete 36-case reshape/refusal matrix, and the unchanged 21-case Python Tensor regression with its public example. These are specific completed qualifications. The [full acceptance ledger](compatibility/full-acceptance.json) remains **HOLD** for all 17 complete subsystem contracts; the historical whole-runtime qualification does not transfer automatically. Exact identities and results are in the [current implementation record](docs/runtime-progress.md).

The integrated **3924 tracked-scan / rank-5 audit candidate** now passes the complete fixed 480-case differentiation matrix and all 25 original rejection controls: 5,976 snapshots and 83,664 fields match exactly. Four fresh 31-unit native builds across Primary and H produce the same image and all 66 product bytes/modes, with every original resource limit retained. The [complete passing480 archive](tests/floating_scan_autograd480_v1/rank5-primary-v3-full480-v1/) preserves all 3,445 original records; the [rank-5 audit repair and cold-build evidence](tools/current_runtime/scan3924_rank5_view_audit_v3/) preserves the source inverses and both hosts' complete reports. The later [3940 public scan/view entry](tools/current_runtime/scan_view_integration_v1/) has also completed its own [original480 execution and original25 controls](tests/floating_scan_autograd480_v1/public-lifecycle3940-full480-v1/). Each execution retains its distinct source, image and physical identity.

The successor **b689 original35 execution** traversed all 35 groups and executed 13,798 of 16,365 required cases: 19 groups passed and 16 failed. Its [complete terminal record](tools/current_runtime/original35_retain800_profile_v1/evidence/original35-baseline-complete-terminal-small-v1/) preserves every reported failure; fixes and subsequent finite reruns retain their separate identities. The historical canonical800 qualification remains a separate result.

## Build the current 3844 runtime

On Linux x86-64 with Python 3.11 or newer, choose a new output directory:

```sh
make native3844-retain800-build \
  HT3844_RETAIN800_OUTPUT=/tmp/heptatorch3844-build
```

`make native-current-build` selects this same entry. Set `HT3844_RETAIN800_PYTHON` to choose another compatible Python executable. The historical `make` and `make test` procedures retain their separately qualified canonical800 behavior.

The [complete public entry](tools/current_runtime/float_cumprod3844_v1/portable-retain800/) restores all 539 frozen repository inputs and its closed four-file entry, builds each of the three successive runtimes, and executes every original source, partition, native and physical admission gate. The [actual public execution](tools/current_runtime/float_cumprod3844_v1/evidence/public99b9-original-control-v1/) records all three complete physical admissions and their exact input identities, together with the authoritative controller streams. All 552 actual physical inputs were read again in full.

The final runtime retains all 800 canonical definitions, 31 compilation units, 66 byte-and-mode-identical product pairs, 64 compiler/linker receipts and all fourteen original limits. Its full source SHA256 is `7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb`; the 13,398,016-byte executable SHA256 is `918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f`.

The executable is `/tmp/heptatorch3844-build/current3844/actual/native/native-first/heptatorch`. The top `report.json` records its exact source, build, admission and basis paths. This command performs the complete build and physical admissions; the separately executed numerical matrices below retain their own references and raw traffic.

## Build and reproduce the combined F64 candidate

The [3951 public entry](tools/current_runtime/f64_clone_dirty_public_v1/) reconstructs seven source stages from the completed 3924 basis:

```sh
make -f Makefile \
  -f tools/current_runtime/f64_clone_dirty_public_v1/Makefile.inc \
  native-f64-clone-dirty-reproduce \
  HT_F64_CLONE_DIRTY_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_CLONE_DIRTY_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_CLONE_DIRTY_OUTPUT=/absolute/path/to/new-output
```

Its actual invocation passed all 22 phases and 535 cases in 299.748538344 seconds with exit zero and empty stderr. The entry checks 242 repository inputs and 69 fixed basis files. Two fresh 31-unit builds produce 34 identical native products; both complete link requests are checked separately. All 14 resource limits and original phase budgets are preserved. Independent readers verify all 4,992 originals / 479,102,933 bytes and the complete execution records.

## Build and reproduce the public F64 clone-parent candidate

The [3950 public entry](tools/current_runtime/f64_clone_parent_public_v1/) reconstructs all six source stages from the completed 3924 basis:

```sh
make -f Makefile \
  -f tools/current_runtime/f64_clone_parent_public_v1/Makefile.inc \
  native-f64-clone-parent-reproduce \
  HT_F64_CLONE_PARENT_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_CLONE_PARENT_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_CLONE_PARENT_OUTPUT=/absolute/path/to/new-output
```

Its new execution passed all 17 phases and 435 cases in 154.160933971 seconds with exit zero and empty stderr. The entry checks 207 repository inputs and preserves 69 fixed basis files. Two fresh 31-unit builds produce 34 byte-identical native products: 31 objects, the executable and two tool snapshots. Both complete link requests are checked separately. The 4,111 original execution files total 431,656,597 bytes; independent restoration and a separate reader verify the complete source, build and matrix records. All fourteen resource limits remain unchanged.

## Build and reproduce the earlier F64 view/matmul candidate

The [3949 public entry](tools/current_runtime/f64_matmul_public_v1/) composes the integrated scan/view lifecycle, F64 permutation, binary-view, strided-view and matmul-view stages. Select the completed 3924 basis directory and its complete HIA aggregate:

```sh
make -f Makefile \
  -f tools/current_runtime/f64_matmul_public_v1/Makefile.inc \
  native-f64-matmul-reproduce \
  HT_F64_MATMUL_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_MATMUL_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_MATMUL_OUTPUT=/absolute/path/to/new-output
```

The output directory must be new. The entry checks all 182 frozen repository inputs before and after execution. Its completed run took 142.921012717 seconds with zero stderr and all 14 phases successful. Both builds produced the same 13,774,848-byte image, SHA-256 `393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91`.

| Matrix on the new public output | Result |
| --- | ---: |
| F64 view matmul forward, gradients and lifetime controls | 18 / 18 |
| F64 strided gradients and refusal controls | 16 / 16 |
| F64 permutation gradients | 8 / 8 |
| Binary permutation gradients | 9 / 9 |
| Existing integration regressions | 260 / 260 |
| Existing F64 lifecycle matrix | 52 / 52 |
| Total | 363 / 363 |

The [HIA implementation](tools/current_runtime/f64_matmul_view_ad_v1/) preserves independent coordinate-contraction and Jacobian expectations, the original failing baseline and complete function inverses. The public entry preserves all 3,418 original execution files. The earlier [strided public entry](tools/current_runtime/f64_strided_public_v1/) retains its separate 345-case qualification.

The 3949 public entry admits dense tracked leaf parents, ranks through four and at most 256 elements. Overlap accumulates gradients in view order. Its three unsupported derived-view activation cases remain clean-refusal controls. The later 3950/3951 increments below add tracked clone parents and version-dirty late activation. General nonleaf parents, unmutated late-activation arithmetic, larger dimensions and full API/device/distributed parity remain implementation work.

## Clone-parent and Version-dirty view increments

The [clone-parent implementation](tools/current_runtime/f64_clone_parent_view_v1/) adds native view construction and reverse-gradient propagation through a bounded chain of owning F64 clones. Its actual matrix passes 435 cases: the existing 363 plus 36 clone-view and 36 clone-matmul cases. The two new matrices passed 2/36 and 0/36 on the fixed parent, then 36/36 each on the new image. Complete source, both baselines, the new cold build and all numerical originals are published in nine archives.

The [Version-dirty leaf-view implementation](tools/current_runtime/f64_version_dirty_view_ad_v1/) separately passes 403 cases. It records the reverse view edge when the original dense owning leaf has enabled gradients and the view's stored Version is older than the real shared Version. Complete geometry, owner, alias and state checks still apply. Unmutated views without a reverse edge remain a separate semantic requirement.

The [combined 3951 implementation](tools/current_runtime/f64_clone_dirty_view_ad_v1/) preserves all six clone-parent function changes and restricts its new lazy rebase to the original leaf-parent predicate. Its 535 cases are a deduplicated union of 493 prior cases plus 42 new mixed add/multiply/matmul interactions. These interactions test both operand orders, one- and two-level clone chains, retained gradients, existing root gradients, Saved-version rejection, rollback and freed-graph behavior. The fixed clone-only image passed 0/42; the combined image passed 42/42 with the same independent expectations. These counts describe separate actual executions and are not added to one another.

Both complete source forms, all 31 units and all fourteen limits are preserved. The combined image is 13,795,328 bytes with SHA-256 `866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac`. Root independently regenerated all 34 source/manifest/unit products and verified the sixteen published archives, containing 8,216 original member occurrences. Duplicate members across archives are evidence copies, not additional cases.

The earlier strided image also has a separate [original84 plus reshape36 complete record](tests/saved3840_public84_reshape36_v1/evidence/f64strided3949-single-cold-complete-originals-v1/): all 120 cases and 39 original negative controls pass, with 4,140 frames and 9,296 compared fields. This record is explicitly a single-cold functional execution.

The [fixed-checkout entry](tools/current_runtime/fixed3924_basis_v1/) can restore the frozen 3924 basis before invoking the existing matmul public entry:

```sh
make -f tools/current_runtime/fixed3924_basis_v1/Makefile.inc \
  native-f64-matmul-checkout-reproduce \
  HT_F64_MATMUL_CHECKOUT_OUTPUT=/absolute/path/to/new-output
```

The [completed clean-checkout execution](tools/current_runtime/fixed3924_basis_v1/evidence/clean-checkout-H-v2-complete-v1/) ran the unchanged entry above on H: 69 basis files, 182 staged inputs, both 31-unit builds and all 363 cases passed. All 3,544 originals / 390,521,208 bytes and independent restoration records are published.

## Original-format builds for the full qualification

The [NG3951 direct cold-pair entry](tools/current_runtime/original35_ng3951_direct_v1/) executes the unchanged original builder twice, admits both actual build.json files with the original strict reader, compares 66 complete source/native products and recovers every canonical800 definition through a whole-source inverse. Independent restoration verifies all 393 registered inputs and 563 originals / 332,244,812 bytes.

```sh
python3 -I -S -B tools/current_runtime/original35_ng3951_direct_v1/verify.py \
  --restore /absolute/path/to/new-restoration \
  --report /absolute/path/to/new-audit.json
```

The restored package includes the executed fresh-build driver. Original source33, F64 1,124 cases / 1,175 sessions, and all 35 groups / 16,365 cases remain the required same-build continuation. The default runtime remains 3844.

## Reproduce the historical 3838 candidate

On Linux x86-64 with Python 3.11 or newer, choose a new output directory:

```sh
make native3838-retain800-build \
  HT3838_RETAIN800_OUTPUT=/tmp/heptatorch3838-build
```

The [complete public entry](tools/current_runtime/f32_saved_fill_incoming3838_v1/portable-retain800/) has a [successful end-to-end execution](tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/public-entry-H-v2-actual/) from 333 fixed Git files. All eight direct phases completed in 1,156.478 seconds; the full 3,838-definition source, 800 canonical definitions, 31 units, 66 product pairs, 64 compiler/linker receipts and fourteen original limits are preserved. The executable is `/tmp/heptatorch3838-build/native/build/native-first/heptatorch`. Set `HT3838_RETAIN800_PYTHON` to select another compatible Python executable.

The complete execution archive contains all 65 declared original records, including the full previous/current physical admission reports. Its successful build is separate from the six observed AD failures described below.

## Use Python Tensor objects

The [functional shape interface](tests/python_functional_shapes_v1/) exports `as_strided`, `flatten`, `permute`, `reshape`, `squeeze`, `t`, `transpose` and `unsqueeze`. These functions use the same owned native Tensor operations as their method forms. Its fixed 72-case matrix on the isolated F64 reshape image matches the preserved actual Torch observations for complete value bytes, shape, strides, storage sharing and gradients; all 18 argument probes agree in outcome or exception type. The linked guide records the image, oracle scope, original failed probe and complete reproduction command.

The [Python client](bindings/python/) exposes Tensor objects backed by the persistent HIA process:

```sh
python3 -I -S -B examples/native_tensor.py \
  --binary /tmp/heptatorch3844-build/current3844/actual/native/native-first/heptatorch
```

The example computes `loss = (x * x).sum()`, calls `loss.backward()`, reads the real `x.grad` Tensor and applies an explicit SGD step. Its [actual execution](tests/native_python_tensor_v1/evidence/H-actual-v1/) returns loss 13, gradient [4,6] and updated parameters [1.5,2.25]. All 21 interface cases and the example pass, covering 358 complete frame pairs across 23 native processes. Arithmetic, differentiation, allocation, aliases and mutations run in HIA.

The lower-level `NativeSession` client also remains available for arbitrary public commands and explicitly versioned profiles. Its [separate qualification](tests/native_python_session_v1/evidence/H-actual-v1/) preserves all 49 original frame pairs.

## Native modules, optimizer and leaf candidates

The [plain SGD optimizer object](tests/native_python_optim_v1/) provides native
parameter groups, gradient clearing, closures and configuration state. Its
25-case matrix passes on both tracked3924 and the detached-F64 candidate;
all parameter updates execute in one HIA transaction.

The [detached-leaf3924 entry](tools/current_runtime/detached_leaf3924_v1/) adds
four HIA repairs for F64 detached owners, same-frame canonical handles and
rank-N leaf gradient dispatch. Its unchanged 50-case detached-leaf and 24-case
reference matrices pass, together with the existing rank-N26 and Tensor21
regressions. The guide records exact source/image identities and the public
build-and-reproduction command.

The [Module and Parameter interface](tests/native_python_nn_v1/) adds registered
parameters, buffers and child modules, traversal, state aliases, Sequential,
native activations and MSELoss. Its unchanged 16-case matrix and five-step
training example pass on the [F64 scalar-sum candidate](tools/current_runtime/f64_sum_ad_v1/),
along with 30 analytic reduction and autograd cases. That candidate implements
all-element F64 sum for ranks 0 through 4 in native HIA, including seed handling,
gradient accumulation, Saved checks and release lifetime.

The [rank-N alias mutation repair](tools/current_runtime/alias_mutation_dispatch_v1/)
admits validated F32 fill through rank 64. On its separately built image, the
fixed shared-Version matrix improves from 26/32 to 28/32; all detached-leaf50,
rank-N26 and Tensor21 regressions pass. Its original F64 view and root-lifecycle
failures remain recorded. Each linked guide identifies the exact executed
source and image; combined-runtime qualification and the full acceptance
ledger remain open.

## Build the 3837 numerical baseline

On Linux x86-64 with Python 3.11 or newer, choose a new output directory:

```sh
make native3837-retain800-build \
  HT3837_RETAIN800_OUTPUT=/tmp/heptatorch3837-build
```

The [complete public entry](tools/current_runtime/joint3837_fill_reshape_v1/portable-retain800/) has executed successfully from 232 immutable Git inputs. Its [fresh end-to-end execution](tools/current_runtime/joint3837_fill_reshape_v1/evidence/public-entry-H-v3-actual/) completed in 495.842 seconds, reconstructed the full 3,837-definition source and produced two byte-identical native images. All 800 canonical definitions, 31 compilation units, 66 product pairs, 64 compiler/linker process receipts and fourteen original limits are retained. The executable is `/tmp/heptatorch3837-build/native/build/native-first/heptatorch`. Set `HT3837_RETAIN800_PYTHON` to select another compatible Python executable.

This command reproduces the 3837 baseline. Its completed numerical qualifications are listed below; the 3836 command separately reproduces its five original matrices in one invocation.

## Build and reproduce the qualified 3836 baseline

On Linux x86-64 with Python 3.11 or newer, choose a new output directory:

```sh
make native3836-retain800-build \
  HT3836_RETAIN800_OUTPUT=/tmp/heptatorch3836-build
```

This public entry has actually reconstructed the full 3,836-definition HIA source and produced two byte-identical native images from a fresh Git checkout. It retains all 800 canonical definitions, verifies all 66 product pairs and preserves all original compiler, linker, stack and image limits. The executable is written to `/tmp/heptatorch3836-build/native/build/native-first/heptatorch`.

To reconstruct the runtime and execute all five frozen public matrices in one command:

```sh
make native3836-retain800-reproduce \
  HT3836_RETAIN800_REPRO_OUTPUT=/tmp/heptatorch3836-regressions
```

This entry restores every frozen compiler and source input, all 180 original consumer source files and all four complete fixed mathematical references. It runs the original source admission and all five native/pure pairs with their original phase budgets. The executable is under `build/native/build/native-first/heptatorch` within the selected reproduction output. The [portable guide](tools/current_runtime/combined_scalar67_ad3836_v1/portable-retain800/README.md) records the exact build and consumer identities. A [fresh checkout executed this complete public command](tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-reproduction-retain800-actual-v1/) in 740.924 seconds and reproduced all five matrices with zero numeric differences. The separate [standalone execution](tests/joint3836_frozen_public_matrices_v1/evidence/actual-retain800-v1/) provides an independent run on the same complete image.

The original [3811 reproduction entry](tools/current_runtime/optimizer_scalar66_powcompat3811_v1/README.md) remains available as `native3811-reproduce`. The historical `make` and `make test` targets retain the separately qualified canonical800 procedure in [current-runtime.md](docs/current-runtime.md).

## Current results

The [complete3837 five-matrix archive](tests/joint3837_frozen_public_matrices_v1/evidence/complete-originals-v1/) preserves all 3,257 original files and 849,434,472 bytes. The [independent portable3837 admission](tools/current_runtime/joint3837_portable_admission_v1/actual-primary-J-v3/) rereads the complete physical input population and verifies every original source, capacity, paired-product and process gate. The [public3837 build entry](tools/current_runtime/joint3837_fill_reshape_v1/portable-retain800/) has completed independent end-to-end reconstruction from its full immutable Git input closure and is available through `native3837-retain800-build`. The 3836 commands above retain their completed public build-and-regression qualification.

| Source/image | Executed scope | Result |
| --- | --- | --- |
| 3924 tracked scans / rank-5 audit | Complete 3,924-function source, 3,720-function retained projection, 31 units and 31,898 external calls; four cold builds across two hosts | All 480 cases PASS; 83,664 fields exact, zero missing snapshots or audit failures; all 25 rejection controls pass; complete original archive independently restored |
| 3845 storage-growth successor | Complete public source/build/admission entry; 31 units, 66 product pairs and 64 compiler/linker processes | Original public execution PASS; complete large physical-record readback is being archived |
| b689 original35 successor execution | 35 groups traversed; 13,798/16,365 cases executed | 19 groups PASS / 16 FAIL in the original whole run; subsequent finite reruns retain separate identities |
| b689 typed ReLU776 successor | 776 cases, 22,104 frames, 76,215 assertions and 559,727 exact words; seven explicit unary/factory successors | [Actual complete pure qualification and supervision PASS](tools/current_runtime/original35_typed_relu776_successors_v1/evidence/native-actual-small-a6ce-v1/); original whole35 status remains separate |
| 3844 floating cumprod | 90 frozen F32/F64 cases, 450 complete snapshots, 6,300 fields and 3,184 public frames | Zero differences against the fixed PyTorch reference; includes NaN payloads, signed zeros, subnormal rounding, empty/noncontiguous/broadcast inputs and F32 double-accumulator recovery |
| 3844 repaired paired build | Complete 3,844-function source; original32 partition preserved, 31 repaired units, 30,931 external calls, all 66 product pairs | Both complete cold builds pass with identical product bytes and modes; original resource limits retained |
| 3844 full physical admission | 115 source files, 3,710 physical inputs, all 31 units, 66 product pairs and 64 compiler/linker receipts | PASS in 501.409 seconds under the original 1,200-second budget; complete parent admission and original object/stack/link-frame readers retained |
| 3844 Python Tensor regression | All original 21 cases and the public native example | 21 PASS; exact loss 13, gradient [4, 6] and SGD result [1.5, 2.25]; original case bodies and expectations unchanged |
| 3844 original84 leaf-view AD | All 84 cases, 504 snapshots, 7,056 fields, 72 backwards and twelve real Saved errors | Zero differences; all six earlier F32 Saved-mutation failures pass with the original expectations |
| 3844 original36 reshape | 24 positive cases, twelve exact refusals, 179 native snapshots and 942 frames | Zero differences across all 2,240 fixed-reference fields and 126 refusal atomic fields; all 21 negative controls reject |
| 3837 retain800 | Five unchanged matrices: 176 cases, including 205,632 exact numerical fields and 88 boundary transactions | All comparisons and original boundary assertions pass; complete originals archived |
| 3837 / HTOPT067 | F64 step-word matrix: 16 cases, 128 cycles, 3,168 snapshots, 38,016 fields and 12,744 frames | Zero differences; complete native and pure originals archived |
| 3837 portable admission | 1,317 physical paths, 31 units, 66 product pairs and 64 compiler/linker receipts | Full source/capacity/native admission passes under the original 1,200-second budget |
| 3837 public build entry | Fresh immutable Git inputs, complete parent/source/projection/paired build | All six phases pass; 495.842 seconds; original limits retained |
| 3838 public entry and admission | Eight direct phases from 333 fixed Git files; paired 13,365,248-byte images; complete previous/current physical admissions | PASS; 1,156.478 seconds; all 65 original execution records restored and archived |
| 3838 original84 differentiation | Every original case retained; 3,132 frames and 589 raw replays | 78 PASS / 6 FAIL on this historical image; the original84 population now passes on the separate3840 repair |
| 3836 retain800 | Four unchanged numerical matrices: 88 cases, 704 cycles, 17,136 snapshots and 205,632 public field checks | Exact agreement; all 14 tamper controls pass |
| 3836 retain800 | 88 boundary cases, 8,976 native frames and complete pure replay | All original transaction assertions pass |
| 3836 retain800 | Public paired build: 31 units, all 66 product pairs, 64 compiler/linker processes | Identical full images; every original800 definition retained |
| 3811 | F32 and mixed parameter/default-step matrix: 48 cases, 384 cycles, 111,744 public field checks | Exact agreement |
| 3811 | Full binary64 optimizer options with F64 parameters: 8 cases, 64 cycles, 18,624 field checks | Exact agreement |
| 3811 | 88 boundary cases, 8,976 native frames and complete pure replay | All declared transaction checks pass |
| 3802 → 3811 | Near-one beta27 matrix: 16 cases, 37,248 exact field checks | 224 field differences → 0 |
| 3802 → 3811 | Public F64 step fill followed by a real update at step 3,845,639,951: 16 cases, 37,632 exact field checks | 187 field differences → 0 |
| 3815 | Genuine F64 leaf-view matrix: 8 cases, 21,728 checks of all 14 tensor fields | Exact agreement |
| 3815 | 164 Storage lifetime cases, 9,094 frames and 25,164 checks | Native execution and pure replay pass |
| 3815 | The unchanged public large-step matrix on the integrated image | 37,632 exact field checks, 0 differences |
| 3815 | Mixed48 genuine leaf views: 9,312 snapshots, all 130,368 original14 fields, 58,560 frames | Exact agreement |
| 3825 / HTOPT067 | F32 scalar-step rounding at 2^24 and 2^32 with real optimizer updates: 16 cases, 38,016 fields, 12,728 frames | Exact agreement; complete originals archived |
| 3822 | 42 F64 cases within the original84 clone/add/mul AD diagnostic | Finite backward/Saved-error paths, public audits and releases pass; fixed-Torch AD comparison in progress |

Every numerical result binds its own whole source, native image, public traffic and fixed reference. Each exact-word matrix retains its original word and signed-zero policy. The finite complex-scalar matrix uses its explicit F32/F64 tolerances above and preserves all raw output words. The beta27 and large-step failures remain available beside the successful successors. [Evidence and interpretation](docs/runtime-progress.md) lists the complete archives and the distinction between public field, lifetime and original whole-runtime qualification.

## Remaining work toward the full rewrite

The frozen inventory contains **2,590 native declarations, 688 derivative declarations and 17 complete subsystem contracts**. Finite matrices and HIA function counts measure implemented and tested scope; complete-declaration and subsystem closure require their full contracts.

The complete 3844 public cold-build chain and its original84 AD/original36 reshape matrices have executed successfully. The bounded CPU successors now include scan, clone-parent, Version-dirty view, nested F64 view, Saved-failure-prefix and complex-scalar increments, each with its own fixed source and image. Whole-function repartitioning has created external-call and object headroom; several local instruction, block and signature limits remain tight. Common-image integration retains the separate original 33 source admissions, 1,124-case F64-view gate and 35-group qualification requirements. Broader open work includes complete dtype/layout and alias semantics, higher-order/forward AD, module and optimizer state dictionaries, Python/C++ frontends, serialization, accelerators, distributed execution, compiler/export integration, data pipelines and platform packaging. The complete [blocker map](docs/runtime-progress.md#full-contract-blockers) retains all 17 gates.

The new optimizer results do not transfer the historical 35-suite qualification to their images. Canonical800 retains its own completed **35 groups / 16,365 cases**, plus the separate **1,124-case F64-view gate**. Each successor needs its own corresponding execution before that qualification can move.

## Source and evidence map

| Path | Contents |
| --- | --- |
| [3844 floating cumprod implementation](tools/current_runtime/float_cumprod3844_v1/) | Whole parent/source inverses, complete partition repair and identical paired native builds |
| [3845 storage growth repair](tools/current_runtime/storage_growth_tail3845_v1/preparation-v1/) | HIA free-tail accounting repair, whole source inverse and before/after native component checks; full runtime/resource qualification pending |
| [Floating cumprod90 actual result](tests/float_cumprod_public90_v1/evidence/native3844-actual-v1/) | All 90 cases and 450 complete snapshots with exact fixed-reference comparison |
| [Complete cumprod reference originals](tests/float_cumprod_public90_v1/evidence/complete-fixed-reference-v1/) | All 23 original files and 27,108,882 bytes, independently restored with original modes and metadata |
| [Joint3837 source and public build](tools/current_runtime/joint3837_fill_reshape_v1/) | Complete fill/reshape source deltas, preserved parent inverses and public build preparation |
| [Joint3837 complete admission](tools/current_runtime/joint3837_portable_admission_v1/actual-primary-J-v3/) | Complete physical source, capacity, object-stack and paired-native admission |
| [Joint3837 five-matrix originals](tests/joint3837_frozen_public_matrices_v1/evidence/complete-originals-v1/) | All 3,257 originals, references, public traffic and full replay |
| [F64 step-word result on3837](tests/adam_step_word_f64_joint3837_v1/evidence/) | All 38,016 fields, native frames and strict pure comparison |
| [3838 incoming-counter repair](tools/current_runtime/f32_saved_fill_incoming3838_v1/) | One metadata-callee change, one complete counter validator, original source gates and paired build records |
| [F64 reshape qualification](tests/f64_reshape113_public36_v1/) | Full 24-case reference and twelve-refusal native protocol preparation |
| [Combined3836 HIA source](tools/current_runtime/combined_scalar67_ad3836_v1/source-package/) | Complete integration of step words, leaf views, differentiation and audit with original inverses |
| [Retained800 public entry](tools/current_runtime/combined_scalar67_ad3836_v1/portable-retain800/) | Fresh source reconstruction, independent paired build and complete five-matrix reproduction |
| [Five-matrix actual result](tests/joint3836_frozen_public_matrices_v1/evidence/actual-retain800-v1/) | Zero exact numerical differences and complete boundary transaction replay on b689e489 |
| [Fresh public reproduction](tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-reproduction-retain800-actual-v1/) | One public Make command restores, builds and executes all five matrices |
| [Complete public build originals](tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-make-retain800-complete-v1/) | All 3,387 original files and 934,572,159 bytes, independently archive-verified |
| [3811 HIA source](runtime/torch_core/adam_scalar66_powcompat3811_v1/) | Whole source, exact derivation, arithmetic leaves and preserved inverses |
| [Platform power implementation](tools/current_runtime/optimizer_platform_power_v1/) | Native HIA log/exp/power implementation, upstream MIT attribution and complete qualification |
| [Portable optimizer entry](tools/current_runtime/optimizer_scalar66_powcompat3811_v1/) | Source recovery, paired build, original regression consumers and Make target |
| [3815 integration](tools/current_runtime/f64_leaf_view_joint3815_v2/) | Exact leaf-view delta, full source/build admission and fresh observed results |
| [Floating step-word implementation](tools/current_runtime/optimizer_scalar67_step64_v1/) | HTOPT067 HIA functions, complete source inverses and all original dual-build artifacts |
| [F32 step boundary result](tests/adam_f32_step_boundary_public16_v1/) | Exact 16-case result, complete fixed reference, public traffic and pure replay |
| [F64 leaf-view AD/audit implementation](tools/current_runtime/f64_leaf_view_ad3822_v2/) | Genuine leaf-view differentiation and the complete retained audit inverse |
| [H execution recovery](reports/primary_offline_H_recovery_v1/) | Verified recovery of the complete archived compiler/runtime inputs after Primary disconnection |
| [Beta27 comparison](tests/adam_beta27_power_f64_public16_v1/) | Fixed reference and complete baseline/candidate execution |
| [Large-step comparison](tests/adam_large_step_f64_public16_v1/) | Public state fill plan, fixed reference, raw native frames and complete replay |
| [Acceptance ledger](compatibility/full-acceptance.json) | Frozen upstream identities and complete subsystem requirements |
| [Canonical runtime guide](docs/current-runtime.md) | Canonical800 tools, full35 and original F64-view qualification |

The [history index](docs/history.md) retains older development lines. The previous long-form progress page remains available at its [immutable Git revision](https://github.com/TrillionniumFoundation/HeptaTorch/blob/6ca5981bbd6617a9d89f3ddf8ece06755412d9e0/README.md). Current instructions and implementation status are maintained here and in the linked implementation record.


## Rebuildable SiLU, resize_, and GELU HIA union

The [frozen source union](tools/current_runtime/resize_gelu_joint_source_r38_v1/README.md) is now published as a complete, reversible three-layer source chain with 3,873 HIA functions in 33 compilation units and its exact 13-module qualified frontend. The five public source carriers reconstruct all layers from the public Joint partition, including every complete inverse. An independent read of the GitHub objects reproduced that chain in a fresh directory.

This fixed image passed 6,379 observer cases, 4,272 original wire sessions and 56 checkpoint/Module/SGD native sessions. Two cold builds produced identical objects, link input and image. The source package includes the unchanged saved-evidence reader and its qualification records; the complete 4.08 GB scientific inventory remains separately retained. See the [independent source reconstruction](tools/current_runtime/resize_gelu_joint_source_r38_v1/evidence/independent-public-source-restore.json) and [independent saved-evidence verification](tools/current_runtime/resize_gelu_joint_source_r38_v1/evidence/independent-saved-union-reader.json).

The newer F64 L1/scalar-broadcast update remains in the main frontend and still needs qualification in the combined image. All seventeen full-contract gates retain their recorded HOLD/open status; this source publication adds a reproducible qualified increment.

