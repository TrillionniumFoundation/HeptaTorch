# HeptaTorch

HeptaTorch develops a PyTorch-compatible runtime in HIA. Its numerical kernels compile to a native Linux x86-64 executable; a Python client supplies the public interface and transport. The current offline release contains **4,634 HIA functions across 64 units**, including SGD, Adam, AdamW, RMSprop and Adagrad.

The full PyTorch rewrite remains in progress. The [frozen acceptance contract](compatibility/full-acceptance.json) tracks 2,590 native schemas, 688 derivative declarations and 17 complete subsystems separately from individual implementations and finite test cohorts.

## Install and run

The **e157e693 / 18640706** release contains the complete HIA source package, native executable and unified client. It installs without network access on Linux x86-64 using Python 3.

```sh
python3 -I -S -B runtime/currente157_public_optimizers_release_v1/INSTALL.py --output "$PWD/.heptatorch-e157"
python3 -I -S -B runtime/currente157_public_optimizers_release_v1/ENTRY.py --package "$PWD/.heptatorch-e157/package" check
python3 -I -S -B tools/current_runtime/currente157_public_optimizers_release_v1/validation-controls/CHECK_INSTALL.py --installed "$PWD/.heptatorch-e157" --entry "$PWD/runtime/currente157_public_optimizers_release_v1/ENTRY.py" --output "$PWD/.heptatorch-e157-smoke"
```

Use new output directories. Installation verifies **130 files / 51,045,327 payload bytes**: the complete source and client, native image, LICENSE and NOTICE. Keep all 48 archive parts and three entry files. The final command checks the installed source and runs the original F32 and BF16 SGD smoke cases through the installed executable.

The [installation guide](tools/current_runtime/currente157_public_optimizers_release_v1/README.md) describes the package and actual checks. [The release identity](runtime/current-release.json) records exact source, image, client and validation scope. [Checkpoint 241](reports/checkpoint241-root-review/ROOT_REVIEW.json) publishes the package; [checkpoint 242](reports/checkpoint242-root-review/ROOT_REVIEW.json) promotes it to the default.

### Native SGD example

```python
from pathlib import Path
import struct
import sys

installed = Path(".heptatorch-e157").resolve()
sys.path.insert(0, str(installed / "client"))
import heptatorch as h

with h.TensorSession(installed / "bin/heptatorch") as session:
    shape = (1, 2, 1, 1, 1)
    parameter = session.from_bytes(
        struct.pack("<2f", 1.0, 2.0), shape,
        dtype=h.float32, requires_grad=True,
    )
    gradient = session.from_bytes(
        struct.pack("<2f", 0.5, -0.25), shape, dtype=h.float32,
    )
    parameter.grad = gradient
    optimizer = h.optim.SGD(
        [parameter], lr=0.25, momentum=0.5,
        weight_decay=0.25, maximize=True,
    )
    optimizer.step()
    print(struct.unpack("<2f", parameter.to_bytes()))  # (1.0625, 1.8125)
```

## Verified current image and installation

| Component | Observed result |
| --- | --- |
| HIA source | 4,634 functions, 45,030 blocks and 213,070 instructions across 64 units |
| Native build | 64 compilations and one link; 16,666,624-byte executable |
| Image identity | SHA256 `186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6` |
| Original image limit | 16,777,216 bytes; 110,592 bytes remain |
| Whole machine inspection | All 64 objects and 27,263 imported calls; required stack 471,696 bytes |
| Offline installation | All 130 files restored, verified and read back |
| Installed native smoke | F32 and BF16 SGD; both cases and all 64 frames pass |
| Installed unified client | Transposed Half Adam case00: 9 stages, 795 frames, 3 native updates and 9 public53 checks pass |

[Formal CI run 53215639530](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53215639530) passes source restoration, the complete native build, whole machine inspection, cgroup/process joins, lossless log output and artifact retention. Its executable exactly equals the release image. The aggregate memory cap remains 4 GiB; native and machine-inspection peaks are 330,665,984 and 299,790,336 bytes. Independent readback covers all 768 artifact members and all 62 original log files.

Package construction and installation pass in 4.309232 and 2.002352 child CPU seconds. The installed smoke passes in 3.669706 child CPU seconds; the unified-client case passes in 4.324702. Both application checks retain the original 90 CPU / 120 worker-wall / 150 outer seconds and 2 GiB limits, exit zero, complete both output streams and finish cleanup.

Case00 uses the installed client with the original native executable path whose bytes equal the release image. The two smoke cases separately verify the installed binary path. The original fixed Torch reference and numerical comparisons remain unchanged.

## Fixed optimizer cohorts

The same e157 native image passes these independently executed cohorts:

| Cohort | Cases | Lifecycle stages or states | Frame pairs | Public53 checks |
| --- | ---: | ---: | ---: | ---: |
| Half/BFloat16 Adam and AdamW, ranks 0/4/5 | 12 | 108 stages | 8,568 | 108 |
| High-rank layout Adam and AdamW, ranks 5/17/64 | 12 | 108 stages | 9,540 | 108 |
| Adagrad | 20 | 180 stages | 13,482 | 180 |
| Low-precision SGD | 20 | 140 states | 14,816 | 300 |
| RMSprop | 20 | 180 stages | 14,198 | 180 |

Both Adam cohorts use the unified release client. The other three use the preceding client; their SGD, Adagrad and RMSprop method bodies are byte-identical to this release. The [complete client relation](tools/current_runtime/currente157_public_optimizers_release_v1/CLIENT14_COMPLETE_INVERSE.json) preserves both full files and the exact changes: removal of the obsolete high-rank Half/BFloat16 Adam guard and its associated documentation update. The other 13 modules and all other method bodies remain unchanged.

The high-rank Adam repair retains the existing geometry, gradient audits, generation checks and release rules. The fixed cohorts cover their declared layouts and lifecycle cases. Complete original scope and records are retained:

- [Adam12](tools/current_runtime/adam_lowprecision_rankn_v1/scoped-rebind-native12-v1/COMPLETE_DELIVERY.json).
- [High-rank layout12](tools/current_runtime/adam_lowprecision_rankn_layout12_native_v1/complete-e157-originals-v3/COMPLETE_DELIVERY.json).
- [Adagrad, SGD and RMSprop](tools/current_runtime/e157_adagrad_sgd_rmsprop_complete_custody_v1/COMPLETE_DELIVERY.json).
- [Local native build and machine inspection](tools/current_runtime/adam_lowp_rankn_e157e693_native65_machine64_v1/COMPLETE_DELIVERY.json).
- [Formal CI](tools/current_runtime/typed_lowprecision_optimizers_ci_v1/actual-ci53215639530/COMPLETE_DELIVERY.json).

Earlier 8b83 F64, repeated-parameter and installed48 results retain their original image and client identities in the previous release record linked from [current-release.json](runtime/current-release.json).

## Current development

### Checkpoint 299: shared entry logic frees native image capacity

The `39db54ac` HIA candidate consolidates four repeated public entry implementations into fixed-mode calls to an existing shared entry. Five existing bodies change in unit28; all original declarations, the other 63 units and all 16 client files remain unchanged. Independent review compares the complete specialized control flow for nine fixed modes.

The unit becomes **76,903 source bytes smaller**. All 64 fresh compilations and the link pass, producing a **16,478,208-byte native image**: **135,168 bytes smaller** than the softmax parent, with **299,008 bytes** free under the original 16 MiB limit.

Complete machine inspection joins **4,801 physical unit definitions and 28,347 imported calls** to all 65 original tool records. Sharing adds one call layer on affected paths; required stack rises by 4,704 bytes to **478,688 bytes**, within the unchanged 8 MiB limit. The combined application candidate will validate these entry changes alongside the mean-clear, clone and NaN-order fixes.

The [checkpoint review](reports/checkpoint299-root-review/ROOT_REVIEW.json) links the complete source/control changes, original native gates and all 64 decoded objects. All **147 original source/control files (42,286,858 bytes)** are preserved in 39 complete archive parts, independently decoded and restored with full byte and file-mode checks. The installed release remains e157e693.

### Checkpoint 298: high-rank mean backward passes all original cases

The `6fa66d74` HIA candidate fixes gradient clearing while storage views still hold the gradient. A private census dispatcher accepts that precise cleared-but-held F32 state and keeps the original validator and non-census calls intact. The complete change affects **three existing functions in two units and adds one private function**; all 16 client files remain unchanged.

The original native cohort now passes **12/12 cases and 96/96 stages** against the unchanged fixed PyTorch reference. Independent review covers **126 original files, 13,221 frame pairs, 96 public graph checks, 48 backward calls, 16 gradient-clear commands and 12 zeroing commands**. Every observed value, storage representation and metadata field matches. All twelve native sessions finish cleanly under the original time and memory limits.

All 64 fresh compilations and the link pass. The complete machine review checks **4,787 physical unit definitions and 28,349 imported calls**; the native image is **16,560,128 bytes**, with **217,088 bytes** left under the original 16 MiB limit. Required stack is **473,984 bytes**.

The old A834 failure remains available with all 123 original files and 12,920 frame pairs, including its exact failing clear operation. The [checkpoint review](reports/checkpoint298-root-review/ROOT_REVIEW.json) links both original runs, the implementation, complete source relations and machine inspection. The installed release remains e157e693; full-rewrite acceptance follows the frozen contract.

### Checkpoint 297: no-argument low-precision clone passes its original native cohort

Half and BFloat16 `tensor.clone()` now select the existing HIA preserve-format copy at ranks zero through four. This adds those two dtypes to one client dispatch guard; numerical copying and gradient handling execute in the original A834 native image.

The new fixed-reference and native cohorts both complete **44 cases and 132 stages**. Independent review covers **358 original files, 16,336 raw frame pairs, 308 clone commands, 176 format queries, 132 public53 checks and 24 backward calls**. The 80 invalid-format rank refusals agree with the original contract. Four no-argument F64 tracked copies retain their existing opcode18 path; all 224 successful typed copies use opcode143. Original time, memory, comparison and cleanup conditions remain unchanged.

The high-rank softmax native cohort also finished: **23/24 cases and 71/72 observed stages match**. Case15 exposes a vector-lane NaN bit-pattern difference in softmax; its scalar tail and log-softmax match. All 202 original files and 2,180 frame pairs are retained while this numerical path is repaired.

The [checkpoint review](reports/checkpoint297-root-review/ROOT_REVIEW.json) links the implementation, complete fixed-reference recovery, native originals and exact remaining failure. The installed release remains e157e693; full-rewrite acceptance follows the frozen contract.

### Checkpoint 296: high-rank F32 softmax and log-softmax compile to native HIA

The new `1d83b101` source adds explicit-axis F32 `softmax` and `log_softmax` for ranks 5 through 64 without gradients. It preserves the existing numerical kernels and extends their geometry handling to noncontiguous and zero-stride inputs. The candidate contains **4,771 HIA functions across 64 units**.

All 64 fresh compilations and the link pass. Independent review joins all 113 source inputs, 4,756 original functions, 15 new helpers, all 65 tool records and **28,467 imported calls** across all 64 objects. The executable is **16,613,376 bytes**, within the original 16 MiB limit with **163,840 bytes** remaining; required stack is **473,984 bytes**.

A newly executed fixed PyTorch reference passes **24/24 cases and 72/72 stages**, including empty tensors, special floating-point values, noncontiguous storage, zero strides and ranks up to 64. The matching HIA application subsequently completed with 23/24 cases and 71/72 stages matching; checkpoint 297 retains the remaining NaN payload mismatch and its complete original evidence.

The [checkpoint review](reports/checkpoint296-root-review/ROOT_REVIEW.json) links the complete implementation, original gates, fixed reference and root comparisons. All 82 original source derivation files are preserved and independently read back. The installed release and full rewrite acceptance counters remain unchanged.

### Checkpoint 295: clone passes all 44 cases; one mean-gradient cleanup failure remains

The new **a8345543 HIA source / 520c2cff native image** passes the original clone cohort: **44/44 cases and 132/132 stages** match the fixed PyTorch reference exactly. Independent review covers all **325 original files and 15,364 frame pairs**, including 132 successful public graph checks and 24 backward calls. The preceding 12 gradient-version differences are resolved.

The original high-rank mean-backward cohort improves to **11/12 passing cases and 94/96 observed stages**. Every completed stage matches the fixed reference. Case 4 still fails at native opcode 92 while clearing its gradient with `set_to_none=True`; its final two stages remain unobserved. The original failed run and complete controls are retained for the next targeted repair.

Both applications use the existing source, native65 and whole-machine gates and retain their original resource limits. The [checkpoint review](reports/checkpoint295-root-review/ROOT_REVIEW.json) links the exact source, native image, controls, original results and independent comparisons. The installed release and full acceptance counters remain as recorded in [current-release.json](runtime/current-release.json).

### Checkpoint 294: combined gradient fixes compile to native HIA

The `a8345543` candidate combines the F64 scalar mean seed repair, the Half/BF16 clone initial-gradient version repair, and exact reference-count checks for F32 rank5..64 gradients held by storage views. Its **4,756 HIA functions / 64 units** passed the complete source check, 64 fresh compilations and one link, and full machine inspection. The executable is **16,560,128 bytes**; all 64 objects and **28,348 imported calls** were checked, with **473,984 bytes** of required stack.

[The complete root review](reports/checkpoint294-root-review/ROOT_REVIEW.json) joins all 113 source inputs, 4,755 prior function identities, all 65 native tool records and the complete machine proof. It also publishes all **325 original files / 15,364 frame pairs** from the preceding clone run, preserving its 32/44 result and twelve gradient-version differences. The original clone44/132 and mean12/96 contracts are being rebound to this candidate. The default installed release and complete-rewrite acceptance counts remain unchanged.

### Checkpoint 293 — Clone lifecycle diagnosis and native F64 mean seed implementation

The **3714fba5** image now executes all **44 clone cases / 132 observation stages**. **32 cases pass**. Independent comparison of every typed observation finds exactly **12 differences**, all in the backward base-gradient version: native `0`, fixed Torch reference `1`; other observation fields agree. Both output streams and cleanup complete. The next HIA patch selects the original first-binding version update for rank-0–4 Half/BF16 clone leaf gradients, including empty tensors. Its complete parent body and inverse are reviewed; combined source and native application qualification follow. [Actual report](tools/current_runtime/lowp_clone_preserved_layout_source_r74_v1/native44-3714-original-v1/REPORT.original.json) · [All132 typed stages](tools/current_runtime/lowp_clone_preserved_layout_source_r74_v1/native44-3714-original-v1/ROOT_TYPED132_REVIEW.json) · [Version patch](tools/current_runtime/lowp_clone_initial_gradient_version_r75_v1/PATCH.json).

The **12b5cf78** candidate implements explicit scalar F64 seeds for tracked high-rank F32 mean backward through the original HIA conversion routines. Seed validity is checked before dtype access. The source gate passes with **4,755 core functions / 64 units**, **4,785 unit definitions** and **28,344 imported calls**. Independent review covers all **113 package members**, all **4,754 original functions**, the complete changed unit, the unchanged client, compiler name/lexical bounds and **33 complete source originals**. Native execution is pending the combined repairs. [Complete HIA source delivery](tools/current_runtime/rankn_mean_f64_scalar_seed_on3714_v2/INSTALL_LEDGER.json) · [Independent source review](tools/current_runtime/rankn_mean_f64_scalar_seed_on3714_v2/root-review/COMPLETE_SOURCE_REVIEW.json).

The original 2c2f mean failure is preserved in full: **123 originals and 7,395 raw frame pairs**, with **61 public53 attempts / 60 successes** and **30 backward57 attempts / 25 successes**. Its **6/12 passing cases and 61/96 observed stages** remain the actual result. Exact replay of the existing case04's 278 requests/responses, with own-child state snapshots, identified a legitimate gradient root held by two storage views. The old count predicate compares total references only with gradient references and rejects this state. Counting, repeated accumulation and gradient clearing are being repaired together. [Complete original streams](tools/current_runtime/f32_rankn_mean_backward_2c2f_actual12_v1/COMPLETE_DELIVERY_LEDGER.json) · [Independent whole-stream review](tools/current_runtime/f32_rankn_mean_backward_2c2f_actual12_v1/root-review/COMPLETE_123_ORIGINALS_AND_7395_FRAMES.json) · [Root review](reports/checkpoint293-root-review/ROOT_REVIEW.json).

### Checkpoint 292 — Native clone graph repair and complete failure records

The **3714fba5** candidate adds four private HIA helpers and changes two original functions for tracked Half/BF16 preserve-format clone layouts, terminal leaf validation and backward dispatch. All **4,748 other original functions**, the mean implementation and prior compiler fixes are preserved. Complete review covers all **113 package members**, both changed units, all **16 client modules** and the controller derivation. [Source and reconstruction](tools/current_runtime/lowp_clone_preserved_layout_source_r74_v1/COMPLETE_DELIVERY.json) · [Independent source review](tools/current_runtime/lowp_clone_preserved_layout_source_r74_v1/native3714-root-v1/root-review/COMPLETE_SOURCE_REVIEW.json).

All **64 fresh compilations plus one link** pass. The **16,551,936-byte** image leaves **225,280 bytes** within the original cap. Independent source/native/machine joins cover **4,784 unit definitions**, **28,333 imported calls**, **316 bound inputs** and a **473,552-byte** required stack. The unchanged 44-case clone application contract is the next execution gate. [Complete machine join](tools/current_runtime/lowp_clone_preserved_layout_source_r74_v1/native3714-root-v1/root-review/COMPLETE_SOURCE_NATIVE65_MACHINE64_JOIN.json).

The previous clone failure is preserved and independently checked: **327 original files**, **11,098 raw frame pairs**, **96 matching typed stages**, and all **18 failed graph-query replies**. The original result remains **26/44 cases**, with 36 unobserved stages unqualified. [Original failure records](tools/current_runtime/lowp_explicit_clone_memory_format_r74_v1/native44-original-2be7-v1/COMPLETE_DELIVERY.json) · [Full raw-frame review](tools/current_runtime/lowp_explicit_clone_memory_format_r74_v1/native44-original-2be7-v1/root-review/COMPLETE_327_ORIGINALS_AND_11098_RAW_FRAMES.json).

Tracked mean backward on 2c2f completed **6/12 cases and 61/96 stages**. Every observed stage matches the fixed reference. Five F64 scalar seeds are rejected at the first backward; one transposed leaf fails the graph audit after a numerically correct backward. Both paths are being repaired in HIA. [Original report](tools/current_runtime/f32_rankn_mean_backward_2c2f_source_v1/failed-native12-v1/REPORT.original.json) · [Independent typed-stage comparison](tools/current_runtime/f32_rankn_mean_backward_2c2f_source_v1/failed-native12-v1/ROOT_TYPED_STAGE_REVIEW.json) · [Root review](reports/checkpoint292-root-review/ROOT_REVIEW.json).

### Checkpoint 291 — Tracked rank-N mean compiles and passes whole machine inspection

The **2c2f451f** candidate passes all **64 fresh HIA compilations and one link**, complete binding of **316 inputs**, and independent source/native/MACHINE joins. The source contains **4,750 core functions**, **4,780 unit definitions** and **28,190 imported calls**. Its new **16,506,880-byte** executable leaves **270,336 bytes** within the unchanged image limit; the checked required stack is **473,248 bytes**. [Complete source](tools/current_runtime/f32_rankn_mean_backward_2c2f_source_v1/COMPLETE_DELIVERY.json) · [Complete native and machine join](tools/current_runtime/f32_rankn_mean_backward_2c2f_source_v1/native2c2f-root-v1/root-review/COMPLETE_SOURCE_NATIVE65_MACHINE64_JOIN.json).

Two compiler blockers are now repaired: the fixed per-function name limit is met at **2,044 / 2,048**, and two extra LF tokens have been removed from the inserted helper. All other statements and control flow are preserved. The preceding **93a761aa** failure remains available with its full **57 tool records**, including **56 successful compilations** before the parser failure. [Original failed build](tools/current_runtime/f32_rankn_mean_backward_93a_source_v1/root-native-failure-v1/build.json) · [Independent parser review](tools/current_runtime/f32_rankn_mean_explicit_none_v1/two_lf_peer_v1/COMPLETE_DELIVERY.json).

The fixed Torch reference passes **12 tracked mean cases / 96 stages**, covering ranks 5–64, leaves and views, duplicate gradient scatter, empty tensors, seed types, four backwards, accumulation and both gradient-clearing modes. Root review covers **all 25 original files**, the unchanged complete **15,400-file** reference site, and the exact shared native/reference scenario and control derivation. Native backward application qualification is the next execution gate. [Reference originals](tools/current_runtime/f32_rankn_mean_backward_reference12_v1/COMPLETE_DELIVERY.json) · [Independent reference and control review](tools/current_runtime/f32_rankn_mean_backward_reference12_v1/root-review/COMPLETE_REFERENCE_AND_NATIVE_CONTROLS_REVIEW.json) · [Root review](reports/checkpoint291-root-review/ROOT_REVIEW.json).

### Checkpoint 290 — Complete rank-N mean result and tracked-backward compiler diagnosis

The **4dcfd0d7** candidate passed all **12 native mean cases / 36 stages**. Independent readback now covers **106 original files**, all **108 archive members**, **1,140 raw request/response frames**, **24 actual mean commands** and **36 successful public graph audits**. Complete typed observations match the fixed reference, and all 349 bound inputs remain unchanged. The tested scope includes F32 rank 5–64, noncontiguous views, offsets, empty tensors and signed zero. [Complete originals](tools/current_runtime/f32_rankn_mean_v1/native12_on4dcf_v1/COMPLETE_DELIVERY.json) · [Independent review](tools/current_runtime/f32_rankn_mean_v1/native12_on4dcf_v1/root-review/COMPLETE_ORIGINALS_AND_WIRE_REVIEW.json).

The new tracked mean implementation passed the complete source gate, then the **cc75ac1c** native build failed at unit 27 after 28 successful compilations. The entire failed build and controller are preserved. Independent inspection found **2,051 unique names** in the query function against the fixed compiler limit of **2,048**; an equivalent UInt64 mask reduces this to **2,044**, while keeping the same accepted actions 4/5/6/7. The separate repaired source still needs native build and backward qualification. [Root review](reports/checkpoint290-root-review/ROOT_REVIEW.json) · [Failed build](tools/current_runtime/f32_rankn_mean_backward_cc75_source_v1/root-native-failure-v1/build.json).

The explicit Half/BF16 clone cohort completed with **26 of 44 cases passing**; its remaining cases are being diagnosed from their original outputs. The installed release and frozen full-rewrite acceptance remain unchanged.

### Checkpoint 289 — Complete native build and machine proof for rank-N mean

The **4dcfd0d7** HIA mean candidate now has a fresh **64-unit compilation plus one link**, complete image binding and independent source/native/MACHINE joins. All **65 original process records**, **4,770 unit definitions**, **28,099 imported calls** and **316 bound inputs** agree. The native image is **16,482,304 bytes**, with **294,912 bytes** below the unchanged image limit. Required stack is **472,176 bytes**.

The **12-case / 36-stage** native mean cohort returned PASS under the original limits, with normal exit and complete process cleanup. Complete case and wire originals are being independently read back. The preceding SOURCE run's 17 selected original files plus its capture manifest are preserved and joined to all three complete source relations.

This checkpoint preserves the actual failed postbuild metadata installation and its corrected v2 controls. It also corrects the root census parser for the two HIA `exports(...)` headers; the compiled source and products are unchanged. [Root review](reports/checkpoint289-root-review/ROOT_REVIEW.json) · [Full native machine proof](tools/current_runtime/f32_rankn_mean_v1/native4dcf-root-v1/originals/COMPLETE64_MACHINE_STACK_PROOF.json) · [SOURCE originals](tools/current_runtime/f32_rankn_mean_v1/on5af9_source_v1/COMPLETE_DELIVERY.json). Tracked mean backward and low-precision explicit-format clone continue in parallel; the installed release and full-rewrite acceptance remain unchanged.

### Checkpoint 288 — HIA all-element mean for high-rank F32 tensors

The new **4dcfd0d7** source implements `mean()` and `mean(dim=None, keepdim=False)` for F32 tensors of ranks **5–64**, up to 262,144 elements, with `requires_grad=False`. Two new HIA functions retain the complete existing stride/reduction ordering and scalar allocation, then use exact F32 division by the element count. One command body and one client branch select the route.

The complete **113-file source gate passes** under the original limits. Independent two-parent review verifies the preceding graph audit fix, all original ABIs and core order, 62 unchanged units and all 16 client files. The combined source contains **4,740 core functions / 45,915 blocks / 218,197 instructions**, with **4,770 unit definitions and 28,099 imported calls**.

All **2,039 original scalar observations** are preserved. An independent integer nearest-neighbor oracle checks 34 count conversions and 1,980 non-NaN divisions; root joins all 9,249 recorded returns, 71 block counters and ten original HIA bodies. Empty and negative-zero components match the fixed reference; 18 NaN payload cases remain observations. These are scalar-component checks. A new native65 build is launched; its complete machine check and the actual 12-case tensor comparison remain pending.

[Root review](reports/checkpoint288-root-review/ROOT_REVIEW.json) · [Complete HIA/client change](tools/current_runtime/f32_rankn_mean_v1/implementation-root-v1/COMPLETE_TWO_UNIT_CLIENT_INVERSE.json) · [Complete source composition](tools/current_runtime/f32_rankn_mean_v1/implementation-root-v1/root-review/COMPLETE113_TWO_PARENT_REVIEW.json) · [Original scalar execution](tools/current_runtime/f32_rankn_mean_actual_provider_review_v1/DELIVERY_LEDGER.json). The installed release and frozen full-rewrite acceptance remain unchanged. Tracked high-rank mean and low-precision explicit-format clone are in progress.

### Checkpoint 287 — complete graph streams and high-rank mean reference

The 5af9 graph run now has complete original-stream readback: **135 original files, 136 ZIP members and 4,369 request/response frames**. Root independently reconstructs all 48 public Owner audits, 12 backwards, 2,962 owned graph queries and eight accumulator queries, including the exact uint64 reply words, payload identities and complete per-case results. All ZIP members pass full header, CRC, content, mode and DEFLATE-EOF checks. This completes the raw-stream gap recorded in checkpoint 286 without rerunning its application.

A fixed PyTorch reference for high-rank F32 all-element `mean` passes **12 cases / 36 stages** under the original limits. Cases cover ranks 5 through 64, repeated and gapped strides, nonzero offsets, empty tensors and negative zero. Both `mean()` and `mean(dim=None, keepdim=False)` are recorded in full. The empty output retains exact bits `0xffc00000`; the repeated and singleton negative-zero cases produce `0x00000000`. All 25 original files, six control inputs and both complete worker/control inverses are verified. These are reference results; the new mean candidate's native build, application comparison and backward implementation remain in progress.

[Root review](reports/checkpoint287-root-review/ROOT_REVIEW.json) · [Complete graph originals](tools/current_runtime/graph53_half_audit_on8e_v1/actual-complete-custody/DELIVERY_LEDGER.json) · [Fixed mean reference](tools/current_runtime/f32_rankn_mean_v1/reference12_v1/DELIVERY_LEDGER.json). The default installed release and frozen full-rewrite acceptance remain unchanged.

### Checkpoint 286 — valid low-precision graph leases pass the Owner audit

The **5af9c4e4 / f205b53f** candidate passes the original graph cohort: **12/12 cases and 36/36 stages**, closing all six failures recorded on the dd860 candidate. The actual run records 48 successful public Owner audits, 12 backwards and 2,962 owned graph queries. Each complete stage object was independently compared with the original fixed PyTorch reference; the application exited normally with both output streams complete.

The change is confined to one failed branch of `half_dtype_audit`: it checks clear Owner status, invokes the existing complete Half/BFloat16 graph-lease predicate, then enters the original view-state and geometry checks. All **4,737 other core bodies**, 63 other units and all 16 client files remain byte-identical. The complete candidate contains **4,738 functions / 45,900 blocks / 218,093 instructions**, with 28,070 imported calls. Its fresh 65-process build and complete 64-object machine review pass under the original limits.

The preceding 8e108 application evidence is now fully transported and independently checked: **21 parts, 861 original files, 37,418,007 uncompressed bytes, and 36,502 raw request/response frames**. That review joins all 441 public audits, 72 backwards, 297 separately saved optimizer stages, and the exact body pins and uint64 geometry of 36 recorded metadata fallbacks. No application or fixed reference was rerun for this transport check. The historical pending core ledger and earlier failures remain unchanged.

[Root review](reports/checkpoint286-root-review/ROOT_REVIEW.json) · [HIA change](tools/current_runtime/graph53_half_audit_on8e_v1/DELIVERY_LEDGER.json) · [Actual graph results](tools/current_runtime/graph53_half_audit_on8e_v1/actual-core/DELIVERY_LEDGER.json) · [Complete evidence](tools/current_runtime/rel8_on_5af9c4e4_v1/root-validation-v1/COMPLETE_DELIVERY.json). The new graph run's larger raw stream archive is being transported separately. The installed release and frozen full-rewrite acceptance remain unchanged; high-rank F32 `mean` is the next implementation under validation.

### Checkpoint 285 — default dtype optimizer state and F64 RMSprop

The combined **8e10881b / 007971b9** candidate passes all **69 cases / 441 stages** in five original native cohorts. The default dtype matrix now passes **16/16** (previous candidate: 8/16), covering SGD, Adam, AdamW and RMSprop across F32/F64 parameters and F32/F64 defaults, including state restoration after changing the default. F64 Adagrad passes **17/17 / 153 stages**. The Half/BF16, F64 leaf and F64 nonleaf explicit-gradient cohorts each pass **12/12 / 48 stages**. Every complete stage object was compared again against the original fixed PyTorch reference, preserving integer tokens and Python numeric types.

The shared HIA state predicate admits an F64 scalar step without deriving its type from the current default. Adagrad uses that predicate, and both RMSprop HIA gates and its public client admit F64 parameters through the existing F64 kernels. The complete source contains **4,738 HIA functions / 45,898 blocks / 218,087 instructions across 64 units**. All 65 fresh native build processes and the independent machine-code check passed under the original limits; the machine review covers 28,069 imported calls and all 316 bound inputs.

[Root review](reports/checkpoint285-root-review/ROOT_REVIEW.json) · [Implementation](tools/current_runtime/optimizer_default_dtype_repairs_on8ef_v1/DELIVERY_LEDGER.json) · [Complete build and application evidence](tools/current_runtime/rel8_on_8e10881b_v1/root-validation-v1/COMPLETE_DELIVERY.json). Five complete carriers preserve all original REPORT, TERMINAL and authoritative job records. The larger raw stream archives were captured; their full transport and independent wire review remain pending here. The earlier default-dtype and graph failures remain available in checkpoint 284. A separate graph-audit candidate is undergoing its original application regression. The installed e157 release and frozen full-rewrite acceptance remain unchanged.

### Checkpoint 284 — F64 Adagrad scalar-step binding and remaining optimizer/graph gaps

The `dd860ee8` HIA candidate admits a private F64 scalar step for the F64 Adagrad parameter path. Complete source review covers all 113 files and all original 4,727 function bodies, including three changed units and two graph-lease helpers. The unchanged client is retained. All **64 fresh compilations plus one link** pass; complete machine review checks **28,009 imported calls**. The executable is **16,457,728 bytes**, with **319,488 bytes** of image headroom and a **472,176-byte** stack requirement.

The original Adagrad cohort now passes **17/17 cases and all 153 stages**, including the default-F64 case that failed at checkpoint 282. Every complete stage matches its fixed Torch reference with exact numeric tokens.

Two further cohorts expose concrete remaining work. Graph validation passes **6/12 cases**; all 24 recorded stages match, while six cases reject the first public53 check with status9. The independent default-dtype matrix passes **8/16 cases**: **84 matching stages, six differing stages and 54 unreached stages**. Six failures occur in scalar-step state binding; two occur at RMSprop F64 admission. All **208 native original files** and **6,152 raw frame pairs** are verified. The original report's 4,847-frame counter covers only its eight completed cases and is preserved.

The fixed default-dtype reference passes all **16 cases / 144 stages**, and its **195 original files** are verified. The original failed binding attempt with the wrong root package argument is retained alongside the corrected independent binding run. Full raw-trace delivery for the Adagrad/graph pair is being completed separately; their original reports, terminals, preparation controls and full case10 trace are included here.

The installed release and the full PyTorch acceptance contract retain their existing scope. Shared scalar-step admission, RMSprop F64 admission and the precise graph rejection are the next implementation targets.

[Root review](reports/checkpoint284-root-review/ROOT_REVIEW.json) · [Complete HIA source delivery](tools/current_runtime/adagrad_f64_step_and_graph_lease_v1/COMPLETE_DELIVERY.json) · [Native and machine results](tools/current_runtime/rel8_on_dd860ee8_v1/root-validation-v1/COMPLETE_DELIVERY.json) · [Original default-dtype failures](tools/current_runtime/optimizer_default_dtype_native16_dd860_v1/actual-baseline-v1/COMPLETE_DELIVERY.json)

### Checkpoint 283 — Half/BF16 explicit gradients for F32 rank-n backward

The HIA leaf and view backward entry points now accept explicit Half/BF16 gradient seeds for F32 tensors of rank 5–64. Two existing false edges select nine typed helpers in the complete `layernorm_interface_r46_v1` unit. The original F32/F64 success paths, accumulation operations and seed lifetimes are preserved.

The `4068b9b0` candidate passes the complete 113-file source check, all 64 fresh compilations and the link. Complete machine readback joins all 65 original process records, all 64 objects and 28,040 imported calls. The executable is 16,461,824 bytes; required stack remains 472,176 bytes.

Native verification passes **36 cases and 144 stages**: 12 Half/BF16 explicit-seed cases, 12 existing F64 leaf-seed cases and 12 existing F64 view-seed cases. Every complete stage matches its fixed reference with exact numeric tokens. The original low-precision baseline remains **0/12**, with its first-backward failures preserved. The low-precision observer also receives two local-variable renames that retain the original case object; numerical comparisons and wire validation rules are unchanged.

All **360 original files** have been restored and checked, including the original reports, terminals, requests and wire records. The candidate builds on checkpoint 281; composition with the separate Adagrad and graph-lease repairs is proceeding. The installed `e157e693` release and frozen full-target contract retain their current scope.

[Root review](reports/checkpoint283-root-review/ROOT_REVIEW.json) · [Complete HIA unit](tools/current_runtime/rel8_on_4068b9b0_v1/root-validation-v1/source/units/layernorm_interface_r46_v1.hepta) · [Source delivery](tools/current_runtime/f32_rankn_lowp_explicit_seed4068_v1/COMPLETE_DELIVERY.json) · [Native and machine results](tools/current_runtime/rel8_on_4068b9b0_v1/root-validation-v1/COMPLETE_DELIVERY.json)

### Checkpoint 282 — F64 Adagrad admission and the remaining scalar-step bind

The HIA Adagrad public-state entry points now accept F64 parameters of rank 0–4. Two existing admission predicates in unit 26 and the matching `Adagrad._parameter` client check change. The complete HIA unit, client and reversible source relations are published. The retained-gradient fixes from checkpoint 281 remain byte-identical.

The `dc5a9f6b` candidate passes the complete 113-file source check, all 64 fresh compilations and the link. Independent readback joins all 65 original process records, all 64 machine objects and 27,976 imported calls. Its 16,445,440-byte executable remains within the original image limit; required stack is 472,176 bytes.

The fixed PyTorch reference passes **17 cases and 153 stages**. The first native run passes **16 of 17 cases**, with **146 matching stages out of 147 recorded stages**. The remaining case uses F64 as its default scalar dtype and reaches the scalar `step` state-binding rejection. The original failure is retained while a dedicated Adagrad repair proceeds. The shared Adam/RMSprop validator is unchanged in this candidate.

All 195 reference originals have been restored and checked. The original native report, terminal and unchanged controls are included. The installed `e157e693` release and frozen full-target acceptance totals retain their current scope.

[Root review](reports/checkpoint282-root-review/ROOT_REVIEW.json) · [Complete HIA unit](tools/current_runtime/rel8_on_dc5a9f6b_v1/root-validation-v1/source/units/scan3920v1_26.hepta) · [Complete source delivery](tools/current_runtime/adagrad_f64_on2817_complete113_v1/COMPLETE_DELIVERY.json) · [Native and machine results](tools/current_runtime/rel8_on_dc5a9f6b_v1/root-validation-v1/COMPLETE_DELIVERY.json)

### Checkpoint 281 — retained high-rank view gradients can be cleared

Retained F32 views of rank 5–64 now clear their public gradient with `grad = None`. The HIA change updates the two existing gradient dispatch functions and uses the existing target validation, assignment and unbind providers. The original six failing view cases now complete both backward passes and gradient clearing.

| Original native cohort | Passing cases | Complete reference phases |
| --- | ---: | ---: |
| Sum/view backward | 12/12 | 48/48 |
| F64 casts | 56/56 | 168/168 |
| F64 seeds for F32 leaves | 12/12 | 48/48 |
| F64 seeds for F32 nonleaf views | 12/12 | 48/48 |
| **Total** | **92/92** | **312/312** |

Every full phase object matches the fixed PyTorch reference, including values, dtype, strides, storage relationships and retained gradients. The cases keep their original plans, clients, comparison code and resource limits. The earlier `9405176f` failure reports remain available.

The complete `2817d436` candidate contains 4,727 core HIA functions across 64 units. All 64 compilations and the link succeeded; independent machine readback joined every unit and all 65 original process records. The native image is 16,445,440 bytes, within the existing 16 MiB limit. The installed `e157e693` release and the frozen full-target acceptance totals retain their existing scope.

[Root review](reports/checkpoint281-root-review/ROOT_REVIEW.json) · [Complete source and original VM records](tools/current_runtime/retained_f32_rankn_gradient_clear2817_v1/COMPLETE_DELIVERY.json) · [Native build, machine proof and all four cohort results](tools/current_runtime/rel8_on_2817d436_v1/root-validation-v1/COMPLETE_DELIVERY.json)

### Checkpoint 280 — Half/BF16 clone graph ownership and complete contiguous32 regression

The HIA candidate `5ef112b3` adds a checked owned-graph admission path for Half/BF16 clone nodes. Three existing public graph query/lease/owner bodies call the new private helper, preserving their prior successful path and the complete original clone geometry and ownership checks. The complete source and reversible changes are published.

The original **32-case contiguous cohort now passes all 96 stages**, including its six previously failing cases. The original PLAN, fixed Torch reference, client and wire auditor are unchanged; the root compares every complete specification and phase with exact JSON number tokens. The complete 113-file source gate, fresh 64-compilation/1-link build and all 64 machine-unit checks pass. The image is **16,441,344 bytes**, with 335,872 bytes remaining under the original image cap; all 27,967 imported calls and the 472,176-byte stack requirement are checked.

A new direct `grad_fn` / `next_functions` / held-Node lifecycle cohort has **5/12 complete passes and 24/36 observed stages**. Every observed phase matches the fixed reference. Six cases reject the first public53 after forward graph observation with status9; case32 completes all three phases and fails the original explicit-backward wire assertion. These original failures remain available while the next ownership and observer corrections are developed.

The first read-only binding and machine checks retained an old 4,726-body identity constant and failed. Their original reports are preserved. The corrected 4,727-body checks run in new output directories and pass against the same original native build. [Source delivery](tools/current_runtime/lowp_clone_public_gradfn_v1/source-on940-v2/COMPLETE_DELIVERY.json), [complete build and application originals](tools/current_runtime/rel8_on_5ef112b3_v1/root-validation-v1/COMPLETE_DELIVERY.json), [fixed graph reference](tools/current_runtime/lowp_clone_public_gradfn_r70_v1/reference12/COMPLETE_DELIVERY.json) and [root review](reports/checkpoint280-root-review/ROOT_REVIEW.json) record the exact scope. The installed e157 release and frozen full-target counters remain unchanged.

### Checkpoint 279 — high-rank view gradients reach their low-rank parents

The HIA candidate `9405176f` routes explicit F32 seeds and checked F64 seed contributions through the existing low-rank view accumulation paths. It changes two private function bodies while preserving the original shared shape, dtype, copy, scatter, ownership and cleanup implementations. The complete source, both unit versions and reversible patch are published.

The complete 113-file source gate, fresh 64-compilation/1-link build, source/image binding and all 64 machine units pass. The source contains **4,726 functions / 45,800 blocks / 217,564 instructions**, and the native image is **16,437,248 bytes**. All **80 original regression cases and 264 complete stages** match their fixed references with the original JSON number tokens preserved.

The original nonleaf-view cohort improves from **0/12 to 6/12 complete passes**, with **42/48 stages** observed and matching. The remaining six cases finish both backward stages correctly, then reject `x.grad = None` on a retained view with native opcode92/status7. The original cohort result remains FAIL while this gradient-clear path is repaired. The prior failed executions, exact before/after Owner captures and source-VM traces are retained as **249 original files** in two fully verified archives. The installed release and full-rewrite acceptance counters are unchanged.

[Root review](reports/checkpoint279-root-review/ROOT_REVIEW.json) · [HIA source and complete inverse](tools/current_runtime/f32_rankn_view_lowrank_accumulator_9405176f_v1/COMPLETE_DELIVERY.json) · [Native build, machine proof and application originals](tools/current_runtime/rel8_on_9405176f_v1/root-validation-v1/COMPLETE_DELIVERY.json) · [Original failure and trace archives](tools/current_runtime/f32_nonleaf_view_failures_capture_vm_custody_v1/COMPLETE_DELIVERY.json)

### Checkpoint 278 — checked low-precision gradient ownership and integrated native regressions

The integrated HIA candidate `d29aab03` admits a nonzero gradient binding for a checked low-rank Half/BF16 leaf. It preserves the original binding validator, matching gradient dtype, complete leaf and gradient graph checks, reference census and prior-error propagation. One existing audit function changes after `dc48e98f`; the other 4,725 function bodies, all 63 other units and eight protected bridge and contiguous-copy bodies remain unchanged. The complete changed HIA unit and source manifest are included alongside the reversible source relations.

The original source gate passes **4,726 functions / 45,798 blocks / 217,561 instructions / 64 units**. A fresh **64-compilation / 1-link** build produces image `7cdfc90a`. Complete MACHINE readback checks **27,960 imported calls** and the original stack and image limits. On this same image, the original backward12, F64-cast56 and F64-seed12 regressions pass **80 cases / 264 stages**. Root compares every complete phase against the fixed references while retaining exact JSON number tokens, and preserves all six original application reports and terminals.

The new contiguous32 execution still records **26/32 PASS and 96 stages**; its six post-close wire-reader failures are being checked against the complete original frame streams. The separate high-rank nonleaf seed cohort records **0/12 PASS and 12 initial stages** on both the earlier image and `d29aab03`. The exact first failed backward prefix has a new complete before/after Owner capture. These original failures remain preserved. The default installed release stays unchanged.

[Root review](reports/checkpoint278-root-review/ROOT_REVIEW.json) · [Source and complete relations](tools/current_runtime/lowp_contiguous_postbackward_audit_r70_v1/COMPLETE_DELIVERY.json) · [Native machine proof](tools/current_runtime/rel8_on_d29aab03_v1/machine-v1/COMPLETE_DELIVERY.json) · [Original regressions and root comparisons](tools/current_runtime/rel8_on_d29aab03_v1/root-validation-v1/COMPLETE_DELIVERY.json)

### Checkpoint 277 — F64 seeds for high-rank F32 nonleaf views

The HIA source candidate `dc48e98f` extends explicit F64 seeds to rank-5-through-64 F32 `as_strided` views. It changes one existing backward call and adds three private helpers. Existing view and seed validation, shape checks, strided F64 loads, F32 conversion, scatter, accumulation, retained-gradient capture and temporary cleanup are reused. The other 4,722 original function bodies and all 63 other units remain unchanged.

The complete source gate passes **4,726 functions / 45,791 blocks / 217,513 instructions / 64 units / 27,949 imported calls**. Root independently checks the complete changed-unit inverse, all 23 source archive parts and 21 original archive members. A new independent fixed Torch reference passes **12 cases / 48 stages** after checking all 15,400 environment files. The original reference execution 17235 remains a recorded exit-9 failure of unknown cause. Native validation is pending and the default release is unchanged.

[Root review](reports/checkpoint277-root-review/ROOT_REVIEW.json) · [Source, complete inverses and reference originals](tools/current_runtime/f32_rankn_nonleaf_f64_seed_dc48_v1/COMPLETE_DELIVERY.json)

### Checkpoint 276 — post-backward ownership diagnosis and complete originals

The exact 140-frame capture now has all **11 original files** preserved and independently restored from Git. The read-only source diagnostic reaches the first status9 in `halfclone2806_global_dtype_audit`: after the existing leaf admission succeeds, branch b19 rejects the gradient pointer created by backward. The original immutable Owner records gradient node **8**; the complete clone, graph and binding predicates are retained. This identifies the next repair site. The contiguous cohort remains **26/32**, and the source interpreter's later scratch-write guard is recorded separately from the native failure.

The earlier a79 forward implementation now has complete original transport: **153 payloads / 136 archive parts / 311 ZIP members / 510 original paths**. Root readback covers every Git payload, and the independent archive inverse checks the complete original path and mode mapping. The old local session **1435 remains UNKNOWN**; its status is not replaced by later successful executions.

[Root review](reports/checkpoint276-root-review/ROOT_REVIEW.json) · [140-frame original capture and diagnostics](tools/current_runtime/lowp_contiguous_clone_view_r70_v1/postbackward140-diagnostic-v1/COMPLETE_DELIVERY.json) · [Complete a79 originals](tools/current_runtime/f32_rankn_sum_forward_a79_v1/native65-machine64-forward12-ai395-v1/complete-originals-custody-v1/TRANSPORT_COMPLETE_DELIVERY.json)

### Checkpoint 275 — tracked low-precision clone/view admission

The new HIA candidate `4a70fd0c` adds a checked clone-to-view selector and updates three admission/backward branches. Its complete source gate covers **4,723 functions / 45,765 blocks / 217,405 instructions across 64 units**. A fresh 64-object build and link pass; the **16,424,960-byte** image `d6bc499b` passes whole-machine inspection of **27,920 imported calls**. Complete source and controller inverses preserve the original structure, ownership, numerical and resource checks.

On this exact image, the existing backward12, F64cast56 and F64-seed12 cohorts pass **80 cases / 264 complete observations**. The contiguous cohort remains **26/32**: all **96 numerical and metadata observations** now match the fixed reference, but cases **10, 11, 14, 24, 25 and 28** fail the third public53 ownership check after backward. The original report is retained, including its 78 completely wire-audited checks; independent comparison counts 90 successful public53 intervals across all case arrays. The new exact 140-frame capture preserves the post-backward Owner for diagnosis and does not qualify the failed cohort.

The earlier C7 four-run archive is now complete: **557 original files / 558 ZIP members / 67 carriers**, with independent whole-Git readback and restoration. Original failures, including the 4a70 binding V1 stale body-count precheck, remain available beside the passing corrected V2 binding. The default installed release and full-target acceptance counters are unchanged.

[Root review](reports/checkpoint275-root-review/ROOT_REVIEW.json) · [Source delivery](tools/current_runtime/lowp_contiguous_clone_view_r70_v1/COMPLETE_DELIVERY.json) · [Actual applications and controls](tools/current_runtime/lowp_contiguous_clone_view_r70_v1/root-native4a70-v1/COMPLETE_DELIVERY.json) · [Complete C7 originals](tools/current_runtime/c7_rel8_backward12_f64cast56_complete_custody_v1/COMPLETE_DELIVERY.json)

### Checkpoint 274

The **c7e29b87** HIA source adds checked explicit F64 seed conversion for F32 direct-leaf backward at ranks 5..64. Seven private helpers preserve the existing shape, stride, initialized-storage, gradient accumulation and lifetime checks. The complete source contains **4,722 functions, 45,749 blocks and 217,283 instructions across 64 units**. A complete caller relocation keeps the original per-unit declaration limits.

A new 64-module native build and link produces the **7e015a9d** executable at **16,420,864 bytes**, with **356,352 bytes** left under the original image limit. Whole-machine inspection passes all 64 objects and **27,897 imported calls**. [The complete source delivery](tools/current_runtime/f64_seed_rankn_leaf_bridge_v1/COMPLETE_DELIVERY.json) retains the full changed-unit, profile, entry and import-occurrence relations; the root independently reconstructs all three source-proof archive members.

The executable passes **seed12 / 48 stages**, **backward12 / 48 stages** and **F64 cast56 / 168 stages**. Every one of the **264 complete observations across 80 cases** matches its fixed Torch reference, including exact value bits and metadata. Each original supervisor exits zero, completes both output streams and cleans up all owned processes within the original limits. [The actual reports and independent comparisons](tools/current_runtime/rel8_on_c7e29b87_v1/root-applications-v1/COMPLETE_DELIVERY.json) preserve the original bytes. [The complete seed12 archive](tools/current_runtime/f64_seed_rankn_leaf_actual12_v1/COMPLETE_DELIVERY.json) also includes all 101 original files and 3,804 frame pairs.

The original seed failures and the first regression attempts remain recorded. Those regression attempts stopped before any case because two worker identity checks still named the old imported-call population; the new runs correct those constants and retain the original computation and resource limits.

[The root review](reports/checkpoint274-root-review/ROOT_REVIEW.json) records this finite result. The combined Half/BF16 clone-to-view repair is undergoing its own complete native application check. Full-rewrite acceptance and the default offline release retain their existing identities.

### Checkpoint 273

The **rel8 compiler is now integrated with the complete 3c6fc5a6 HIA source**. All 4,715 runtime function bodies retain their checkpoint 272 identities. A new 64-module build and link produces the **90d226cd** executable at **16,404,480 bytes**, saving **131,072 bytes** and leaving **372,736 bytes** under the original image limit.

The actual whole-machine check passes all 64 objects and 27,806 imported calls. A separate comparison of the old and new builds checks **128 objects, 2,625,332 instructions and 38,824 short-branch replacements**, including complete control-flow, relocation, register and linked-image relations. [The source and machine delivery](tools/current_runtime/rel8_on_3c6fc5a6_v1/core-v1/COMPLETE_DELIVERY.json) retains the original reports and complete controller inverses.

The new executable independently passes **backward12 / 48 stages** and **F64 cast56 / 168 stages**. [All 216 complete observations](tools/current_runtime/rel8_on_3c6fc5a6_v1/root-applications-v1/COMPLETE_DELIVERY.json) match the fixed Torch references under the original resource limits. These are new application executions on this image.

The Half/BF16 contiguous client extension has a separate fixed **32-case / 96-stage** reference. Its original native run on the preceding 3b116ae6 image passes **26 of 32 cases**. The six tracked transpose, gapped-offset and channels-last cases complete exact forward observations, then fail public53 with status9 before backward. [The original failure](tools/current_runtime/lowp_contiguous_public_v1/root-native-failed-v1/REPORT.json) and [all 90 observed stage comparisons](tools/current_runtime/lowp_contiguous_public_v1/root-native-failed-v1/INDEPENDENT_COMPLETE_COMPARISON.json) remain intact. An exact 97-frame diagnostic captures the unchanged Owner before and after the first refusal; repair of this validation path continues.

[The root review](reports/checkpoint273-root-review/ROOT_REVIEW.json) records the active result and remaining work. Full binary proof and case-stream transport continues separately. The default offline release and whole-rewrite acceptance counters retain their existing values.

### Checkpoint 272

The new **3c6fc5a6** HIA source fixes whole-sum backward through a high-rank view whose base leaf has rank at most four. Four private bridge functions preserve the original shape, gradient, ownership and release checks; 4,710 existing function bodies remain unchanged. The [complete source delivery](tools/current_runtime/rankn_sum_view_lowrank_bridge_v1/COMPLETE_DELIVERY.json) includes the original bodies, complete source/profile inverses, source checks and independent Owner review.

The same freshly compiled **3b116ae6** native image now passes two independent application cohorts:

| Cohort | Cases | Complete stages | Native frames | Public53 checks | Differences |
| --- | ---: | ---: | ---: | ---: | ---: |
| F32 rank5–64 whole-sum backward, including low-rank-base views | 12 | 48 | 4,553 | 48 | 0 |
| Fourteen public casts with F64 parents in four fixed layouts | 56 | 168 | 5,138 | 168 | 0 |

[Every backward stage](tools/current_runtime/integrated3c6fc5a6_native65_backward12_f64cast56_v1/backward12/INDEPENDENT_COMPLETE_COMPARISON.json) and [every F64 cast stage](tools/current_runtime/integrated3c6fc5a6_native65_backward12_f64cast56_v1/f64cast56/INDEPENDENT_COMPLETE_COMPARISON.json) independently matches the fixed Torch reference, preserving the original JSON numeric tokens. Both executions retain the original 90 CPU / 120 worker-wall / 150 outer seconds and 2 GiB limits, exit zero, complete both output streams and finish cleanup.

The strict backward observer now recognizes only the exact legitimate metadata/release fallback frames and the exact read-only ownership probe after public53. A separate read-only audit of all 3,549 old frames preserves the original four status9 failures and the original failed application. The F64 reference adds 42 new parent-type cases while retaining the 14 existing F64 offset-strided controls; its previous unknown execution remains unchanged.

The [root review](reports/checkpoint272-root-review/ROOT_REVIEW.json) records the complete native build, all64 machine checks and all216 new application observations. The default offline release and whole-rewrite acceptance counters remain unchanged. Work continues on F64 gradient seeds, contiguous memory-format behavior and the rel8 compiler integration.

### Checkpoint 271

The original successful **rel8 exact-D7 formal CI** artifact is now preserved in full: **543 parts / 106,689,933 decoded ZIP bytes**, with all parts independently read back from Git and joined to the original archive identity. The [complete delivery](tools/current_runtime/rel8_exact_D7_formal_ci_v1/original-success-complete-artifact-v1/COMPLETE_DELIVERY.json) connects the archive to the already-published audit of 636 outer members, 523 nested members, 17 bootstrap processes, 65 runtime build processes and the complete 128-object paired comparison. This records the original successful run; integration of the rel8 compiler with the newer composed runtime remains pending.

The [original forward12 report](tools/current_runtime/a79_polynomial_composition_v1/original-forward12-polynomial24-results-v1/FORWARD12_REPORT.json), [PolynomialLR24 report](tools/current_runtime/a79_polynomial_composition_v1/original-forward12-polynomial24-results-v1/POLYNOMIAL24_REPORT.json) and [independent comparison of all 223 phases](tools/current_runtime/a79_polynomial_composition_v1/original-forward12-polynomial24-results-v1/INDEPENDENT_ALL223_COMPARISON.json) now have their complete original bytes in the repository. The executions and earlier failure records retain their original identities.

The [cast cohort scope correction](reports/checkpoint271-root-review/CAST56_ORIGINAL_DOMAIN_CORRECTION.json) records the original plan precisely: **42 F32 cases and 14 F64 offset-strided cases**, all passing on c8e33ae4. F64 dense, empty and channels-last cases are being added as a separate fixed cohort. [The root review](reports/checkpoint271-root-review/ROOT_REVIEW.json) keeps these results separate from whole-rewrite acceptance.

### Checkpoint 270

The **c8e33ae4** candidate repairs channels-last validation in the 14 public tensor conversion methods. The native runtime now passes the complete original **56-case / 168-phase** cohort, including the five cases that failed on the preceding image. The run recorded **5,117 request frames, 168 public ownership audits, 50 conversions and 32 backward calls**, with zero reference differences. An independent comparison checked every original specification and observation while preserving the numeric JSON tokens.

The HIA patch changes one existing validation function, adding two blocks and 17 instructions. The other 4,710 functions and 63 units remain byte-identical. Its complete source package passed the original gate, followed by 64 fresh compilations, one link and complete MACHINE64 readback of 27,758 imported calls. The unified client preserves the rank-N backward additions and adds the same 14 conversion methods without Python numerical computation.

The [complete source, client and diagnostic delivery](tools/current_runtime/cast14_channels_last_followup_v1/COMPLETE_DELIVERY.json), [actual native cast report](tools/current_runtime/cast14_channels_last_followup_v1/root-native65-machine64-cast56-v1/cast56/REPORT.json), [independent comparison](tools/current_runtime/cast14_channels_last_followup_v1/root-native65-machine64-cast56-v1/cast56/INDEPENDENT_ALL168_COMPARISON.json) and [root review](reports/checkpoint270-root-review/ROOT_REVIEW.json) retain the exact original inputs and results. The earlier 51/56 cast failure and the df393480 backward12 failure remain recorded. The four nonempty high-rank views still require their dedicated low-rank leaf-gradient bridge and a fresh application run. Full native object and case-stream custody is continuing; the default e157 release and whole-rewrite acceptance counts are unchanged.

### Checkpoint 269

**PolynomialLR and rank-N F32 sum now share one complete HIA source, including the new reverse-mode implementation.** The [forward composition](tools/current_runtime/a79_polynomial_composition_v1/COMPLETE_DELIVERY.json) and [backward composition](tools/current_runtime/a79_polynomial_backward_composition_v1/COMPLETE_DELIVERY.json) retain all original bodies outside the declared changes. The latter has 4,711 functions, 45,665 blocks and 216,919 instructions across 64 units and passes the original complete source gate. Its [backward source and client](tools/current_runtime/f32_rankn_sum_backward_source_v1/COMPLETE_DELIVERY.json) and [12-case / 48-stage native controls](tools/current_runtime/f32_rankn_sum_backward_native_controls_v1/COMPLETE_DELIVERY.json) include complete inverse relations. The combined backward application remains a separate acceptance step.

**The fixed 14-method cast reference passes all 56 cases and 168 observations.** [The original report](tools/current_runtime/tensor_public_casts14_v1/fixed-reference-v6/actual/REPORT.json) and [terminal](tools/current_runtime/tensor_public_casts14_v1/fixed-reference-v6/actual/TERMINAL.json) record 50.694001 child CPU seconds and 57.397717 wall seconds under the unchanged limits. Complete installed-site audits still check all 15,400 files before and after execution; their work queue now uses four bounded lanes.

The actual combined 3bd native image passes the original forward12 / 24-stage and Polynomial24 / 199-stage applications. Its first cast56 execution passes 51 cases and exposes five channels-last failures: half and bfloat16 fail the public object audit; chalf, cfloat and cdouble fail logical-value export. [The complete original failure report](reports/checkpoint269-root-review/cast56-original-failure/REPORT.json) is retained, including every observed stage and traceback. These five cases remain open. Complete successful-application reports and original byte archives are being published with the next native delivery.

**The rel8 formal CI result has an independent complete admission review.** [The original success core](tools/current_runtime/rel8_exact_D7_formal_ci_v1/original-success-core-v1/COMPLETE_DELIVERY.json) retains 199 original API, report, request, terminal and stream files. The independent reader checks all 636 archive members, 523 nested members, the original 17/65 tool processes and all 2,665,815 paired records. It records 38,585 rel8 replacements. Transport of the full original binary archive continues separately.

The default e157 installation and full PyTorch acceptance contract keep their existing identities and scope. [Root review](reports/checkpoint269-root-review/ROOT_REVIEW.json) binds the new source deliveries, actual terminals, open cast failures and remaining integration work.

### Checkpoint 268

**High-rank F32 whole-tensor sum now passes the actual native forward cohort.** The a79 HIA source compiles as 64 modules plus one link; whole-machine inspection checks all 64 objects and 27,589 imported calls with the original 14 limits. The actual executable passes all 12 cases and 24 complete observations for ranks 5, 6, 17 and 64: 756 frame pairs, 24 public53 checks and zero bit or metadata differences against the unchanged fixed Torch reference. Root review independently compares every complete case and stage while preserving original JSON number tokens. [The native build, machine inspection, binding and application records](tools/current_runtime/f32_rankn_sum_forward_a79_v1/native65-machine64-forward12-ai395-v1/CORE_DELIVERY.json) include the exact controls and full inverse relations. The actual application exits zero with both streams complete and cleanup finished in 1.084080 child CPU seconds and 1.656838 wall seconds.

**PolynomialLR's complete native originals are now retained in Git.** [The complete custody delivery](tools/current_runtime/optimizer_scheduler_v1/polynomial-lr-v1/native-executions-custody-v2/COMPLETE_DELIVERY.json) preserves all 507 files / 149,185,374 original bytes, including the failed first build, diagnostic compilations, successful 65-process build and machine readback. All 71 archive parts and their full inverse were read back. The earlier 24-case / 199-stage numerical result retains its original identity.

**The next reverse-mode cohort has an executed reference.** [All 12 cases and 48 phases](tools/current_runtime/f32_rankn_sum_backward_reference12_v1/COMPLETE_DELIVERY.json) cover the initial state, forward result and two backward calls, with complete gradient-layout observations and the original warning retained. HIA backward validation and the combined PolynomialLR/rankN runtime continue separately.

[The new rel8 formal CI run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53261004416) succeeded on checkpoint 267, including the original 17-process bootstrap, native65, machine64 and paired comparison. Its [original final report](reports/checkpoint268-root-review/REL8_CI_FINAL_REPORT_ORIGINAL.json) records 2,665,815 complete proof records and 38,585 rel8 replacements. Complete original-artifact transport is still in progress. [The complete bytes from the earlier interrupted paired run](tools/current_runtime/rel8_short_jump_v2/paired55291_complete_original_transport_v1/COMPLETE_DELIVERY.json) are also preserved; that earlier execution remains failed with an unknown cause.

The default e157 release and the full-rewrite acceptance counters retain their existing scope. The a79 build/application archive has been captured and verified remotely as 510 original files; its Git transport is being completed. [Root review](reports/checkpoint268-root-review/ROOT_REVIEW.json) records the finite results and remaining integration gates.

### Checkpoint 267

**Native PolynomialLR passes all 24 cases and 199 lifecycle stages against the fixed Torch reference.** The new HIA implementation covers chained and closed-form finite scalar learning rates in the frozen cohort. A one-edge repair restores the original ConstantLR dispatch before the new polynomial modes. The complete source gate, 64 compilations plus link, and all 64 machine objects pass. The application records 6,568 frame pairs, 346 native scheduler commands, 96 SGD updates and 199 object audits. Independent root review compares every case specification and all 199 complete observations while preserving original JSON number tokens. [The complete application delivery](tools/current_runtime/optimizer_scheduler_v1/polynomial-lr-v1/actual-native24-v2/COMPLETE_DELIVERY.json) includes all 174 original files and the earlier failures. The complete native-image archive and release integration remain in progress.

**High-rank F32 whole-tensor sum has a complete forward source candidate.** It adds an Owner-owned 64-axis plan for no-grad inputs and passes the original complete source gate. All 12 fixed-reference cases / 24 observations pass for ranks 5, 6, 17 and 64. The preceding ccbe image passes every initial observation and refuses all 12 public sum calls with status 7, confirming the actual missing entry. [The 108-file delivery](tools/current_runtime/f32_rankn_sum_forward_a79_v1/COMPLETE_DELIVERY.json) preserves the complete source and client, all reference attempts, baseline streams and an independently verified restoration of all 488 original files. Candidate native execution and high-rank backward remain open.

**Fourteen tensor conversion methods are implemented in the public client.** `cpu`, `byte`, `char`, `short`, `int`, `long`, `bool`, `half`, `bfloat16`, `float`, `double`, `chalf`, `cfloat` and `cdouble` dispatch through the existing HIA conversion path. The full source inverse preserves the other 15 modules and every previous method body. The frozen 56-case application check is still in progress; both interrupted reference executions retain their actual failure status. [Source and controls](tools/current_runtime/tensor_public_casts14_v1/durable-source-v2/COMPLETE_DELIVERY.json) are available now.

**The exact-D7 rel8 compiler has a new once-on-push formal CI gate.** Preparation verifies 224 complete fixed inputs, all 523 archived members and the original source, bootstrap17, native65, MACHINE64 and paired128 controls. Each heavy stage retains its original 600-second / 4-GiB service bound. [The workflow delivery](tools/current_runtime/rel8_exact_D7_formal_ci_v1/INSTALL_LEDGER.json) retains all original preparation results and complete artifacts. Its first hosted result will be recorded after execution.

[Checkpoint 267 review](reports/checkpoint267-root-review/ROOT_REVIEW.json) records these exact scopes. The installed default release and full acceptance counts remain unchanged.

**Compact compiler.** A one-function HIA emitter change implements short RBP displacement encoding. The other 127 function bodies and all 128 ABIs remain unchanged. Source verification covers 39,456 actual phase cases; all 17 bootstrap processes pass and both self-hosted generations are byte-identical. Rebuilding the unchanged e157 runtime produces a **16,252,928-byte image**, saving **413,696 bytes** and leaving **524,288 bytes** under the original limit. The separate image passes whole 64-object machine inspection. The paired comparison now passes all 128 actual objects: 2,580,494 instructions, 81,714 branches, 52,640 direct calls and 27,263 imported calls. Its only encoding changes are 137,700 legal RBP displacement reductions; both complete linked images are reconstructed and verified. [Checkpoint 243](reports/checkpoint243-root-review/ROOT_REVIEW.json) retains the original results. Application and formal resource qualification for this separate compiler candidate continue. The default release uses the qualified MOV32 image.

**Native StepLR.** The 4,648-function HIA candidate now passes the complete source gate, a fresh 64-object build plus link, whole machine inspection, and **all 6 public cases / 47 stages** against the fixed Torch reference. The application performs **63 native scheduler commands, 16 SGD updates and 47 successful object audits** over 1,071 complete frame pairs. HIA performs LR multiplication, coefficient evaluation and signed epoch progression; the client is now a real `optim` package with `optim.lr_scheduler.StepLR`. Its SGD group handling matches the observed distinction between a rejected negative constructor default and accepted finite signed group learning rates. The [complete StepLR delivery](tools/current_runtime/optimizer_scheduler_v1/V6_NATIVE_CLIENT_APPLICATION_DELIVERY.json) retains the exact client, full source and machine relations, all application frames, and previous failures. General float-gamma closed-form equivalence, Tensor LRs, fractional epochs and arbitrary-size Python integers remain open.

**RReLU public interface.** The [new native candidate](tools/current_runtime/public_rrelu_f32_v1/README_NATIVE_V2.md) passes **18/18 cases and all 52 stages**, including output and gradient bits, complete RNG states, public gradient-node names and single-parent edges, module representation, scalar/empty/view cases, train/eval and no-grad behavior. All 2,963 frames succeed. The native class-52 mapping and module-line correction resolve the baseline metadata failures; the numerical and RNG kernels are unchanged. Independent read-only review associates all 52 actual object audits to their stages and explains the inherited post-synchronization transport counters. All 171 original v2 files and the separate whole-capsule restore are retained.

**Cat and Stack public interfaces.** The new functional exports and native class-50/51 mappings match all **32 fixed-reference cases / 94 stages** numerically and all 30 gradient-node names. The original new-image checker remains failed because it treated post-synchronization counters as actual audit-frame positions. The [independent full-stream review](tools/current_runtime/public_cat_stack_f32_v1/INSTALL_LEDGER_NATIVE32_SUPPLEMENT_v2.json) passes all 5,722 original frames and exactly associates all 94 successful audits; original reports remain unchanged. The [variable-parent source delivery](tools/current_runtime/public_cat_stack_variable_parents_v1/COMPLETE_DELIVERY.json) preserves the failed 99e64d3b application and publishes the d690c378 correction: map the tagged logical parent-record address before physical bounds checks. The [new application](tools/current_runtime/public_cat_stack_variable_parents_v1/address-fix/native91824/COMPLETE_DELIVERY.json) now passes **16/16 cases and all 46 stages**: 9,600 complete frame pairs, 46 successful audits and 136 ordered parent-edge queries, including 22 `None` edges. Repeated parents, empty inputs, mixed gradient requirements and views retain their observed Torch behavior. The original failed execution remains recorded.

[Checkpoint 245](reports/checkpoint245-root-review/ROOT_REVIEW.json) publishes these results and the compact compiler's complete paired instruction, function and linked-image records. The latter include 342,949,551 decoded instruction-record bytes, 32,779,487 bytes of function relations and 20,316,021 bytes of linked-image relations; independent restoration checks the entire archive and gzip stream. These candidates are being combined for an integrated application build. The default installation above remains the qualified e157 release.

**Additional scheduler coverage.** Eight fixed-reference StepLR cases add 81 observations for floating gamma, multiple groups and explicit epochs. All numerical values, types and states match. The original native checker result remains failed; an independent review passes all 2,206 original frames after identifying commands by both frame and command index. The [delivery](tools/current_runtime/optimizer_scheduler_v1/V7_FLOAT_GAMMA_MULTIGROUP_DELIVERY.json) includes both results. A separate [whole-body archive](tools/current_runtime/optimizer_scheduler_v1/COMPLETE_THREE_NATIVE_CUSTODY_DELIVERY.json) now retains all 931 original native-build files across the three StepLR versions, with a complete independent inverse check.

**ExponentialLR.** The new public scheduler passes **12/12 cases and 105 stages**, including resume initialization, direct `get_lr`, multiple groups, signed coefficients, integer learning-rate behavior and state restoration. The application uses 184 native scheduler commands, 38 SGD updates and 105 successful audits over 3,025 complete frame pairs. LR arithmetic executes in HIA. The client correction preserves supplied `initial_lr` key order; existing StepLR bodies and the v6 HIA image remain unchanged. The [complete delivery](tools/current_runtime/optimizer_scheduler_v1/EXPONENTIAL_LR_V1_COMPLETE_DELIVERY.json) preserves the earlier 10/12 failure and the corrected execution.

**New formal compiler run.** [Checkpoint 246](reports/checkpoint246-root-review/ROOT_REVIEW.json) installs one independent push-triggered workflow for the compact compiler's complete original bootstrap, fresh native build, machine inspection and paired comparison. Local preflight passes, and all 197 existing input paths match current `main`. The workflow keeps the original 4 GiB / 600 second service bounds and all 14 native limits. Its actual hosted result will be recorded separately after execution.

**Integrated image and complete records.** [Checkpoint 247](reports/checkpoint247-root-review/ROOT_REVIEW.json) retains all **607 original files / 136,687,314 bytes** for the combined 6a423d87 image. This image passes its fresh 65-process native build, complete machine inspection, RReLU 18/52 and StepLR 6/47. Its graph-address successor is tracked separately.

**Recovery of the successor.** The 4f86c8f1 successor completed source, native, machine and component checks, but the execution environment reset its temporary directory before the full original files were archived. The [record of retained and missing artifacts](reports/checkpoint247-root-review/INTEGRATED4F86_CUSTODY_BOUNDARY.json) preserves the original executor receipts. A new persistent recovery build and new application records are required. The training reference exited with signal 9 before its final report; its cause remains unknown and it does not qualify the complete training cohort.

**LinearLR and the combined source.** [Checkpoint 248](reports/checkpoint248-root-review/ROOT_REVIEW.json) adds 20 private HIA functions for LinearLR and preserves the existing scheduler bodies. Its standalone source/native/machine checks and 122 scalar component cases pass. The [complete core delivery](tools/current_runtime/optimizer_scheduler_v1/linear-lr-v1/CORE_DELIVERY.json) contains the original source, client, component results and machine proof. The new [combined source](tools/current_runtime/integrated42cc3d30_source_v1/COMPLETE_DELIVERY.json) integrates this implementation with RReLU and the corrected variable-parent graph: **4,668 functions, 45,286 blocks and 214,997 instructions across 64 units**. Its application qualification is tracked separately.

**Compiler CI preparation repair.** The first compact-compiler hosted run stopped while preparing bootstrap paths, before any bootstrap/native/machine/paired execution. [The original failure](tools/current_runtime/frame_disp8_ci53230079614_failure_v1/FAILURE_CORE_DELIVERY.json) is retained. A [separate v2 workflow](tools/current_runtime/frame_disp8_e157_formal_ci_v2/COMPLETE_DELIVERY.json) creates six exact canonical input files and executes the original bootstrap runner unchanged. Its complete 217-file preflight passes; the hosted result remains pending at this checkpoint.

**Stable reference inputs.** A [complete readback-checked local copy](tools/current_runtime/fixed_torch215_localization_v1/INSTALL_LEDGER.json) preserves all 15,400 fixed Torch site files and 794,430,212 bytes, with new physical identities recorded explicitly. Application limits remain 90 CPU / 120 worker-wall / 150 outer seconds and 2 GiB. The [d690 complete native archive](tools/current_runtime/public_cat_stack_parents_d690c378_native65_machine64_v1/COMPLETE_DELIVERY.json) now preserves the full source, all native products and the machine proof behind the previously published variable-parent application result.

**LinearLR and MultiStepLR application checks.** [Checkpoint 249](reports/checkpoint249-root-review/ROOT_REVIEW.json) publishes LinearLR **24 cases / 166 stages** and MultiStepLR **24 cases / 204 stages**, with type-sensitive learning rates, optimizer state and scheduler state matching the fixed PyTorch reference. Their numerical updates execute in native HIA. The [LinearLR delivery](tools/current_runtime/optimizer_scheduler_v1/linear-lr-v1/PUBLIC24_DELIVERY.json) preserves the complete original streams. The [MultiStepLR delivery](tools/current_runtime/optimizer_scheduler_v1/multi-step-lr-v1/CORE_DELIVERY.json) preserves its full original reports and controls and explicitly records the raw stream files lost in an environment reset; those original executions have not been replayed.

**Microbatch gradients and combined training.** The [cat/stack microbatch delivery](tools/current_runtime/public_cat_stack_microbatch4_v1/INSTALL_LEDGER.json) passes **4 cases / 36 stages**, including two-backward gradient accumulation, clearing gradients to `None`, a third fresh backward, repeated parents and retained graph metadata. The combined 42cc3d30 image passes its [fresh 65-process build and complete 64-unit machine check](tools/current_runtime/integrated42cc3d30_native65_v1/COMPLETE_DELIVERY.json). Its [original training run](tools/current_runtime/integrated42cc3d30_training4_original_v1/COMPLETE_DELIVERY.json) completes all **4 cases / 52 stages** but remains **FAIL**: four loss values differ from the reference by one F32 ULP. The complete original training streams and a separate read-only wire review are retained. This combined training cohort is not qualified.

**F32 sum ordering and combined training.** [Checkpoint 250](reports/checkpoint250-root-review/ROOT_REVIEW.json) fixes the four one-ULP training loss differences by routing dense F32 sums of at least eight elements and rank at most four through the existing tail-first eight-lane reduction. The [source change](tools/current_runtime/public_f32_sum_dense_avx2_v1/INSTALL_LEDGER.json) modifies one HIA function, adding four blocks and nine instructions. All other 4,667 function bodies and all ABI headers remain byte-identical. The new **e5b9115d** source passes its complete source check and [fresh native build and 64-unit machine inspection](tools/current_runtime/integratede5b9115d_native65_machine64_v1/COMPLETE_DELIVERY.json).

The [new combined training run](tools/current_runtime/integratede5b9115d_training4_v1/INSTALL_LEDGER.json) passes **4 cases / 52 stages**, with **22,106 wire frames, 48 scheduler commands and 52 successful public audits**. Every recorded loss, parameter, gradient, RNG state, optimizer state, scheduler state and graph observation matches the fixed PyTorch reference. All four original loss differences are resolved. The complete 68 original training files and 204 original native build files are preserved. The original 42cc3d30 training failure remains available under its original execution identity.

**MultiStepLR on the combined image.** [Checkpoint 251](reports/checkpoint251-root-review/ROOT_REVIEW.json) adds a [new complete MultiStepLR run](tools/current_runtime/integratede5b9115d_multistep24_v1/INSTALL_LEDGER.json) on the e5b9115d / f7c09dba image: **24 cases, 204 stages, 347 native scheduler commands and 87 SGD updates** all match the fixed reference. All 174 actual output files are preserved in a complete 241-file archive with the client and controls. The 16-file client adds MultiStepLR while retaining the other client files and existing scheduler implementations.

**ConstantLR native core.** The [ConstantLR core](tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/CORE_DELIVERY.json) extends three existing HIA functions without adding declarations. Its complete source check, fresh 65-process native build and 64-unit machine inspection pass. All **254 scalar component cases**, including the 122 existing LinearLR cases and 132 ConstantLR cases, pass against their scalar reference. Its public application delivery is recorded separately.

**Compiler CI final join repair.** The [original v2 hosted run](tools/current_runtime/frame_disp8_ci53235896912_failure_v1/FAILURE_CORE_DELIVERY.json) passed source, bootstrap, native, machine and paired stages, then failed at the final header-role assertion. A [complete read-only review](tools/current_runtime/frame_disp8_ci53235896912_failure_v1/header-join-repair-v1/COMPLETE_DELIVERY.json) verifies all 987 original files and joins the actual MACHINE HIA execution record with the unchanged paired header proof. The original run remains failed. The [new v3 workflow](tools/current_runtime/frame_disp8_e157_formal_ci_v3/COMPLETE_DELIVERY.json) uses the corrected join, preserves all stage algorithms and resource bounds, and has passed the complete 218-input preflight. The first failed hosted run now also has its [complete 543-member original artifact](tools/current_runtime/frame_disp8_ci53230079614_failure_v1/COMPLETE_ARTIFACT_DELIVERY.json) available.

**ConstantLR public execution.** [Checkpoint 252](reports/checkpoint252-root-review/ROOT_REVIEW.json) publishes [24 ConstantLR cases and 183 stages](tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/PUBLIC24_DELIVERY.json) against the fixed PyTorch reference. All type-sensitive scheduler and optimizer observations match, including **314 native scheduler commands, 83 SGD updates and 5,747 wire frames**. A separate complete read-only review checks all stages and frames; the complete 293-member archive preserves the original controls and application streams.

**ConstantLR in the combined source.** The [b7b7e8eb source and client](tools/current_runtime/optimizer_scheduler_v1/constant-lr-v1/d5-composition-v1/DELIVERY.json) combine the existing e5b9115d runtime with ConstantLR by replacing three existing HIA bodies and the scheduler client module. The other 4,665 HIA bodies and the other 15 client files remain unchanged. Its independent [complete 113-file source gate](reports/checkpoint252-root-review/b7-original-source-gate/source-check-v1/REPORT.json) passes under the original 10 CPU / 15 worker-wall seconds and 256 MiB limits: **4,668 functions, 45,304 blocks, 215,077 instructions and 64 units**. The complete source archive and restoration controls are published. Native and application qualification of this combined candidate are tracked separately.

**Formal compiler CI passed.** The [original v3 hosted run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53240657605) on commit `7f73f94e8989ed081ece885e02e396116608bbe8` completed successfully, including source, 17 bootstrap processes, 65 native build processes, all 64 machine units, 128 paired objects, the final header join and artifact upload. [Original run, job and artifact API records](reports/checkpoint252-root-review/formal-v3/) are preserved. Complete artifact reader custody is a separate delivery; the earlier failed runs retain their original results.

**Sum and mean boundary checks.** [Checkpoint 253](reports/checkpoint253-root-review/ROOT_REVIEW.json) preserves the [original 36-case / 108-stage cohort](tools/current_runtime/integratede5b9115d_sum_boundaries36_v1/INSTALL_LEDGER.json): **34 cases pass and two fail**. Dense inputs around 8,192 elements pass. The failures isolate a broadcast F32 sum ordering difference and the initial mean gradient version. All six original execution reports, terminals, case outputs and request/response streams have been recovered from the preserved ZIP prefix and checked against the complete reports; the missing original archive suffix is recorded explicitly.

**Mean gradient ownership repair.** The [HIA source repair](tools/current_runtime/f32_mean_initial_gradient_version_v1/DELIVERY.json) adds mean's kind `63324` to the existing owned-contribution decision in `expm1_previous_incoming_describe`. Three instructions are added, with no new blocks or calls. The other 4,667 complete function bodies, the numerical mean backward implementation and the general version accumulator remain unchanged. Its original bounded source check passes. A separate read-only audit retains all 98 frames of the original failed case; execution of the repaired unified image is tracked in its own delivery.

**Combined sum, mean and ConstantLR runtime.** [Checkpoint 254](reports/checkpoint254-root-review/ROOT_REVIEW.json) publishes the complete **240d4341** source: **4,671 HIA functions, 45,335 blocks, 215,204 instructions and 64 units**. The [combined source](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/DELIVERY.json) adds three private helpers for row-wise F32 broadcast reduction and repairs mean's initial gradient ownership decision. The [fresh 65-process build and 64-unit machine inspection](tools/current_runtime/integrated240d4341_native65_machine64_v1/COMPLETE_DELIVERY.json) pass with a **16,384,000-byte executable**, 27,476 imported calls and 471,744 bytes of required stack. All 204 original build files are preserved.

**Both concrete failures are resolved on that image.** The [new 36-case / 108-stage cohort](tools/current_runtime/integrated240d4341_sum_boundaries36_v1/INSTALL_LEDGER.json) passes every recorded value, type, metadata and backward comparison, including the broadcast sum, mean gradient version and 8,191/8,192/8,193-element boundaries. All 3,572 frames and 108 public audits are preserved in complete archives. The [new ConstantLR run](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/constant24-v1/DELIVERY.json) passes **24 cases / 183 stages**, with 314 native scheduler commands and 83 SGD updates on the same image and unified client. The original failed executions retain their results.

**Complete formal compiler result.** The [v3 success delivery](tools/current_runtime/frame_disp8_e157_formal_ci_v3/original-success-v1/COMPLETE_CORE_DELIVERY.json) verifies all **988 original artifact members**, 17 bootstrap and 65 build processes, 64 machine units, 128 paired objects and all 2,644,487 paired-proof lines. Its independent join matches every original final-report field and the four real bounded services. This qualifies the recorded e157 compiler experiment; hosted verification of the new 240d runtime is tracked separately.

**Hosted verification of the new combined runtime.** The [240d formal workflow](tools/current_runtime/integrated240d4341_formal_ci_v1/COMPLETE_DELIVERY.json) restores its complete source and toolchain from the same checkout. All **116 delivery files and 54 declared execution inputs** have complete root readback. It starts once on this trigger's main-branch push, builds 64 objects and one executable under the original 600-second / 4 GiB service limit, then runs the complete 64-unit machine inspection in a separate bounded service. Its result is pending at this checkpoint; the expected executable is `dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4`.


## Full rewrite acceptance

Full-target counters remain **0/2,590 completely qualified schemas, 0/688 completely qualified derivative declarations and 0/17 completely qualified subsystems**. Each counter requires its complete contract to pass; these counters are distinct from implemented HIA functions and passing finite cohorts.

Remaining contracts cover ABI and storage lifetime; all dtypes and layouts; native schemas, views and mutation; differentiation and frontend dispatch; neural networks, optimizers and schedules; randomness and serialization; accelerators and distributed execution; compilation/export and data pipelines; platforms and final integration.

The [full acceptance contract](compatibility/full-acceptance.json) contains the exact 17 gates and frozen PyTorch source identity. Original failures, incomplete qualifications and executions with unknown termination remain recorded under their original identities.

**Unified training on 240d.** [Checkpoint 255](reports/checkpoint255-root-review/ROOT_REVIEW.json) publishes the [four complete training cases](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/training4-v1/COMPLETE_DELIVERY.json): **52 stages, 12 backward passes, 48 scheduler commands and 22,106 frames**, all matching the original fixed reference in numerical values, types and metadata. The same 240d image and unified client16 execute repeated parents, cat/stack, transposes and empty tensors through the recorded training lifecycle. All original execution files and the complete archive have independent byte and observation readback. [The exact-source hosted run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53245903493) started automatically from checkpoint 254; its final result is tracked separately.

**Self-contained 240d offline package.** [Checkpoint 256](reports/checkpoint256-root-review/ROOT_REVIEW.json) publishes the [complete candidate installer](tools/current_runtime/current240d4341_unified_runtime_release_v1/COMPLETE_DELIVERY.json). Its 48 transport parts reconstruct **132 files / 51,100,399 bytes**: the complete 113-file HIA source package, unified client16, exact native executable, license and notice. Actual offline installation verifies every member's full content, compression EOF and mode. Two native SGD sessions using the installed binary and client pass for F32 and BF16, including all 64 frames.

```sh
python3 -I -S -B runtime/current240d4341_unified_runtime_release_v1/INSTALL.py --output "$PWD/.heptatorch-240d"
python3 -I -S -B runtime/current240d4341_unified_runtime_release_v1/ENTRY.py --package "$PWD/.heptatorch-240d/package" check
```

[The exact-source formal run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53245903493) completed successfully in all 16 steps. Complete artifact admission and the remaining same-image application deliveries are tracked before promoting this candidate to the default release.

**Optimizer regressions on the unified 240d image.** [Checkpoint 257](reports/checkpoint257-root-review/ROOT_REVIEW.json) publishes [all five complete cohorts](tools/current_runtime/integrated240d4341_optimizer_regressions_v1/INSTALL_LEDGER.json). They pass **84 cases / 716 stages**, **60,810 complete frames** and **876 successful public audits** on the exact 240d native image and client16, with every original reference, observer and comparison retained. All 1,182 original files / 111,437,636 bytes are preserved by 83 transport parts and a complete independent restoration.

| 240d cohort | Cases | Stages | Frames | Public audits |
| --- | ---: | ---: | ---: | ---: |
| Half/BFloat16 Adam and AdamW | 12 | 108 | 8,568 | 108 |
| High-rank layout Adam and AdamW | 12 | 108 | 9,540 | 108 |
| RMSprop | 20 | 180 | 14,338 | 180 |
| Adagrad | 20 | 180 | 13,548 | 180 |
| Low-precision SGD | 20 | 140 | 14,816 | 300 |

**MultiStepLR and LinearLR on 240d.** [Checkpoint 258](reports/checkpoint258-root-review/ROOT_REVIEW.json) publishes the [two complete application cohorts](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/schedulers3-v1/COMPLETE_DELIVERY.json): **24 MultiStepLR cases / 204 stages** and **24 LinearLR cases / 166 stages**. They execute **631 native scheduler commands and 156 SGD updates**, with all **10,490 frames** and **370 public audits** retained. Both original native executions pass under the unchanged limits. The complete original archives, original numerical observations and separate readback records are published; ExponentialLR, RReLU and the remaining StepLR release checks retain their separate pending state.

**Reproducible continuation from the published package.** [Checkpoint 259](reports/checkpoint259-root-review/ROOT_REVIEW.json) records [complete recovery from the immutable release and native archives](tools/current_runtime/integrated240d4341_recovery_v1/COMPLETE_DELIVERY.json). It restores all **132 release files and 204 native-build originals**, passes the original complete source gate, and checks **348 current inputs and 64 objects** before subsequent application work. The restored image and client are byte-identical to the published 240d package. Original process identities and completed test results retain their original records.

**Complete hosted qualification of the 240d build.** [Checkpoint 260](reports/checkpoint260-root-review/ROOT_REVIEW.json) publishes the [complete original hosted run](tools/current_runtime/integrated240d4341_formal_ci_v1/actual-run53245903493-v1/COMPLETE_DELIVERY.json): [run 53245903493](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/53245903493) succeeds on all 16 steps. Its fresh 64-object build and link produce the exact **16,384,000-byte dc7da3f5 image**, and the complete machine check joins **27,476 imported calls** with **471,744 required stack bytes**. The native and machine services peak at **327,835,648** and **299,405,312 bytes** respectively under the original 4 GiB cgroup bound. All **397 artifact members / 130,480,266 decoded bytes**, 65 original tool terminals, full original job log and independent readback are preserved by 125 transport parts. This qualifies the frozen build and machine checks; the default release and full PyTorch acceptance remain separate.

**Open repeated-dimension F32 sum gap.** [Checkpoint 261](reports/checkpoint261-root-review/ROOT_REVIEW.json) preserves a [new fixed 24-case rank-3/rank-4 baseline](tools/current_runtime/f32_sum_repeatdims_baseline24_v1/INSTALL_LEDGER.json). All 24 cases complete forward and backward under the original limits; **13 match and 11 differ**, with 44 output-bit comparisons differing across the forward/backward observations. Every other compared field, including gradients, matches. For example, shape `(2, 3, 8)`, strides `(0, 0, 1)`, and offset 2 yields 1.0 on the current image versus 6.0 in the fixed reference. The complete reports and terminal records are preserved. The original raw-stream archive was captured before the executor disconnected, and **11 of 19 transport parts** reached Git; the remaining eight are explicitly unconfirmed. The 240d candidate remains experimental while this numerical gap is repaired and checked against the same reference.

**Remaining frozen-image scheduler and RReLU regressions.** [Checkpoint 262](reports/checkpoint262-root-review/ROOT_REVIEW.json) publishes [four complete native application cohorts](tools/current_runtime/f32_mean_initial_gradient_version_v1/composition-v1/recovered-applications-v1/COMPLETE_DELIVERY.json): ExponentialLR **12 cases / 105 stages**, RReLU **18 / 52**, StepLR **6 / 47**, and floating-gamma/multiple-parameter-group StepLR **8 / 81**. All **44 cases / 285 stages** pass against the fixed references. Their **9,265 frames**, **460 native scheduler commands**, **66 SGD updates** and **16 RReLU backwards** are preserved in four complete archives containing **498 members / 32,114,353 bytes**. Each archive has an independent complete byte, stage and wire readback. Earlier preparation failures are preserved separately. The rank-3/rank-4 sum gap recorded in checkpoint 261 remains open.

**HIA short-branch compiler successor.** [Checkpoint 263](reports/checkpoint263-root-review/ROOT_REVIEW.json) publishes an [independent compiler source candidate](tools/current_runtime/rel8_branch_compiler_v1/source-stage-v1/COMPLETE_DELIVERY.json) that selects short x86-64 branches after layout relaxation. It preserves all **128 original function interfaces** and **121 unchanged function bodies**, with seven modified bodies and six new helpers. The complete HIA lowering and original two-unit source checks pass: **134 functions / 1,702 blocks / 8,753 instructions**, split into units of 5,918 and 2,835 instructions. The existing 2 MiB workspace and all 14 caps are retained. The finite source checker passes **124 layout and displacement-boundary cases** and rejects ten substantive mutants. Native bootstrap and whole machine correspondence are the next qualification steps; the installed compiler remains unchanged.

**HIA repeated-dimension sum repair and native compiler bootstrap.** [Checkpoint 264](reports/checkpoint264-root-review/ROOT_REVIEW.json) publishes the [new HIA rank-3/rank-4 sum implementation](tools/current_runtime/f32_sum_repeat_rank34_source_v1/INSTALL_LEDGER.json), adding eleven private helpers while preserving the old rank-2 computation. The new runtime completes all 64 compilation units and linking, and complete machine checks decode **27,493 imported calls**. The [original rank-3 cohort](tools/current_runtime/f32_sum_repeat_rank34_ccbe_application_v1/INSTALL_LEDGER.json) now passes **12 cases / 36 stages with zero differences**, repairing its six earlier failing cases; the root independently compares all complete observations with the frozen Torch reference. Rank-4 and the earlier 36-case regression remain pending. A subsequent executor reset removed the new native archive before its 85 parts were uploaded, and removed the rank-3 raw wire files; complete source, control, report and terminal records are preserved and the missing transport is explicit. Separately, the [HIA short-branch compiler bootstrap](tools/current_runtime/rel8_branch_compiler_v1/bootstrap-v1/COMPLETE_DELIVERY.json) completes **17 native steps** with **byte-identical first and second generations**. The earlier sum baseline's [preserved ZIP prefix](tools/current_runtime/f32_sum_repeatdims_prefix_recovery_v1/INSTALL_LEDGER.json) now independently recovers all **214 original execution files** from its four cohorts without replaying them; the original ZIP tail remains absent.

**Rank-3/rank-4 sum repair qualified on both original cohorts.** [Checkpoint 265](reports/checkpoint265-root-review/ROOT_REVIEW.json) completes the [rank-4 cohort](tools/current_runtime/f32_sum_repeat_rank4_persistent_v2/INSTALL_LEDGER.json): **12 cases / 36 stages, zero differences**. Together with the already completed rank-3 cohort, all **24 original cases** now match, including the 11 cases that failed before the HIA repair. The [original 36-case regression](tools/current_runtime/f32_sum_ccbe_original36_regression_v1/INSTALL_LEDGER.json) also passes **108 stages / 3,572 frames / 108 public audits** with zero differences. Root independently compares every complete specification and observation from the new 48 cases with the frozen references using exact Python types. All 498 new original execution files and all 20 archive parts are preserved.

The [new durable ccbe build](tools/current_runtime/integratedccbe2dd1_durable_native65_v1/COMPLETE_DELIVERY.json) compiles all 64 units and links a byte-identical **16,416,768-byte executable**. Its complete image transport and full 64-object machine proof are published; all 27,493 imported calls and the original 471,744-byte stack requirement pass. The source constructor's separate 10.000981-second CPU failure is preserved, while the independent complete 113-file source check passes under its original limit. The earlier rank-3 raw-stream gap and earlier native-archive gap remain explicit. The default release and full-target acceptance counters are unchanged.

**Short-branch compiler workspace repair and full native build.** [Checkpoint 266](reports/checkpoint266-root-review/ROOT_REVIEW.json) moves the short-branch scratch area beyond the complete original 256-entry export table. The HIA compiler retains its original 2 MiB workspace, all 128 original interfaces, 121 unchanged bodies and all 14 caps. Its source gate passes **124 finite layout cases** and rejects **11 substantive mutants**, including the previous overlapping placement. The [new bootstrap](tools/current_runtime/rel8_branch_compiler_v1/bootstrap-v2/COMPLETE_DELIVERY.json) completes all **17 processes** with byte-identical self-hosted generations.

The repaired compiler builds the unchanged 240d runtime in **64 compilations plus one link**. Its **16,252,928-byte image saves 131,072 bytes**, leaving 524,288 bytes under the original limit. The [complete machine check](tools/current_runtime/rel8_branch_compiler_v1/exact-D7-native65-machine64-v2/COMPLETE_DELIVERY.json) passes all 64 objects, 27,476 imported calls and the 471,744-byte stack requirement. Full paired instruction, control-flow and relocation acceptance remains open: the first attempt ended with exit -9 after writing a partial proof, with no final report. Its cause remains unknown, and the [actual failed execution](tools/current_runtime/rel8_branch_compiler_v1/paired-D7-v2-attempt1-failure/COMPLETE_DELIVERY.json) is preserved. The default compiler and runtime remain unchanged.
