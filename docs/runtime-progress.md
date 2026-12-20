# Current HIA implementation and remaining contracts

## Active runtime identities

| Candidate | HIA source | Native image | Current role |
| --- | --- | --- | --- |
| 3949 F64 view/matmul public candidate | 12,998,619 bytes; `c0d503bee37beeaaf9db1256f003e257e63a66367b26863f2f94a57475deab52` | 13,774,848 bytes; `393661764a92a71e63155589a9f5f357e4146744fdcd0b459afd79daa09cde91` | Five source stages, two fresh native builds, 34 compared native products and 363 numerical cases PASS in one public invocation; explicit candidate |
| 3949 F64 strided public candidate | 12,997,142 bytes; `d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e` | 13,770,752 bytes; `ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626` | Public source/build pair and 345 numerical cases PASS; original22 plus four F64 controls retain separate passing executions |
| 3940 integrated scan/view public candidate | 12,969,678 bytes; `cee4f3851d6425adc3700f7d3e7a14e37414409ee941192eddbf31c3beb9c2bb` | 13,742,080 bytes; `61ee5e72dd842d913c52c66713c55aad7087332fb7d53702005ec91f0f7cad03` | Public paired source/native build, original480, original25 controls and complete-record independent restoration PASS on this distinct public output |
| 3924 tracked scans / rank-5 audit | 12,854,503 bytes; `41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398` | 13,639,680 bytes; `e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603` | Complete source and four identical cold builds across Primary/H PASS; all fixed480 native observations and original pure25 controls PASS; fresh portable public entry qualification in progress |
| 3845 storage-growth successor | 12,613,081 bytes; `096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6` | 13,402,112 bytes; `033efae27a773e81c8e939431571ad4e92be5ac0e37767a89297a016ff463d67` | Original complete public source/native/physical-admission execution PASS; full large-record archival readback continuing |
| 3844 floating-cumprod successor | 12,608,599 bytes; `7fa7698f10af69faf394a76c063987657fd3c2c7a51b188694d8a393f1a563bb` | 13,398,016 bytes; `918b1bdf51d933aac6b056b02892d7a57eaccfccdce7841f012ef6cf6e9cdf8f` | Complete source, paired native build and full3710-input physical admission PASS; all90 frozen F32/F64 forward cumprod cases and unchanged Tensor21/public example PASS; public cold-build entry PASS and selected by native-current-build; all819 original execution records independently restored |
| 3840 Saved-reference repair | 12,592,828 bytes; `215c7185138cf782728dc0a919b3ff32193a6bf105134c28cb40fe72998daca1` | 13,381,632 bytes; `8d7b99003ef84ed707a7e529b42e990a609d1ea36e3e3b25d786b0ad4e275aac` | Complete physical admission, all original84 strict fourteen-field AD cases and all original36 reshape/refusal cases PASS |
| 3838 incoming-counter successor | 12,576,479 bytes; `59845fcaf77e9e1577d073106f699ef53fd3014a963938d713d8aed438c40dec` | 13,365,248 bytes; `616260077276cc99de3aaeb30ef8aad03a3f6e226805e7b738f7efee127fa7ff` | Complete public entry, source, paired build and current physical admission pass; original84 is 78 PASS / 6 FAIL |
| 3837 retain800 / HTOPT067 | 12,572,609 bytes; `e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323` | 13,361,152 bytes; `c201ef5f16b96f73cd9859c68520f56d575b5778462df615653c4999598efa25` | Public fill/reshape integration; five frozen matrices, F64 step16 and independent portable physical admission pass |
| 3836 retain800 / HTOPT067 | 12,564,779 bytes; `1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0` | 13,352,960 bytes; `b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057` | Combined step-word, leaf-view AD and audit runtime; retains all canonical800 definitions; five original regression matrices pass |
| 3811 | 12,464,498 bytes; `73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859` | 13,209,600 bytes; `8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3` | Independently reproducible scalar65/66 optimizer runtime with platform-compatible power |
| 3815 | 12,485,885 bytes; `0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1` | 13,225,984 bytes; `837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f` | 3811 plus the qualified F64 leaf-view metadata/lifetime delta |
| 3825 / HTOPT067 | 12,532,492 bytes; `bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406` | 13,320,192 bytes; `0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd` | 3811 plus actual floating-point step-word bias correction and preserved older protocols |
| 3822 | 12,496,776 bytes; `8299b017cee0cb67efb698e876da99ef4e6e5a12b27e20f73186f188dee9944a` | 13,234,176 bytes; `de2443f987bbcd2db644d194ba63c85611e548833246c952b1bf0a74973c4d4e` | 3815 plus genuine F64 leaf-view AD admission and corrected public audit |

These candidates build through 31 units. The historical retain800 records compare 66 source/native products per independent build; the integrated public entries compare 34 native products and check the complete source stages separately. The native image budget remains 16 MiB. The 3815 source changes three existing function bodies and adds four functions; the other 3,808 parent bodies remain byte-identical. Its projection and partition preserve all complete reachable function bodies and the original unit limits.

The [3811 portable entry](../tools/current_runtime/optimizer_scalar66_powcompat3811_v1/README.md) restores its source and original toolchain from committed inputs. Its default all-matrix reproduction with beta27 has completed all 11 phases, reproducing every frozen product byte and mode. The root Makefile exposes this entry as `native3811-reproduce`; the canonical800 default target remains separately bound to its historical full-gate source.

## Implemented components and observed results

### Integrated F64 views and matrix multiplication3949

The [public matmul entry](../tools/current_runtime/f64_matmul_public_v1/) extends the [qualified strided entry](../tools/current_runtime/f64_strided_public_v1/) through one additional complete-source stage. Its 182 repository inputs are checked before and after execution. The full source has 3949 definitions and its reachable runtime has 3745. All fourteen original resource limits remain in force; every source-stage change retains its complete inverse.

The [matmul HIA delta](../tools/current_runtime/f64_matmul_view_ad_v1/) replaces three existing functions and adds no helpers. It admits validated F64 views as matmul inputs and maps their reverse gradients to the parent, retaining legacy, Saved-version and freed-state checks. Unselected parent coordinates receive zero, overlap accumulates in logical view order, and shared parents or repeated operands merge their contributions.

The 18 new cases use independent scalar coordinate contractions and Jacobian expectations frozen before the baseline run. They cover left/right/both views, overlap, shared parents, repeated operands, vector/matrix combinations, batch broadcasting, rank four, empty rows, zero strides, retained gradients, stale Saved versions, rollback and freed-graph retries. The original strided image passed 0/18; an intermediate implementation fixed forward execution but retained a backward-admission failure. The corrected source passed all 18. Original failed attempts retain their own identities and records.

The new public invocation completed in 142.921012717 seconds with exit zero, empty stderr and 14 successful phases. Two complete builds used 64 compiler/linker processes without object reuse. All 34 native products and both complete link requests agree. The new first image passed matmul18, strided16, permutation8, binary9, integration260 and lifecycle52: 363 cases. Its archive preserves 3,418 original files and 320,720,539 original bytes, including every prepared source stage, both builds and every numerical request/response. Verification checks all original bytes and modes; restoration does not transfer physical execution qualification.

The separate 3940 public image also passes the [unchanged original480 matrix and original25 controls](../tests/floating_scan_autograd480_v1/public-lifecycle3940-full480-v1/): 40,656 frames, 5,976 snapshots and 83,664 fields with zero differences. Independent restoration and pure replay passed on its complete record. Results on the 3940, strided3949 and matmul3949 images overlap in scope and must not be summed as global PyTorch coverage.

F64 view admission remains bounded to dense tracked leaf parents, ranks through four and at most 256 elements. Lifecycle52 includes three unsupported derived-view activation controls. Late activation semantics are being checked against upstream behavior. Nested/non-leaf views, larger tensors, full APIs, devices and distributed execution remain open. The overall full-acceptance status remains HOLD, none of its 17 complete contracts is closed, and native-current-build still selects 3844.

### Tracked floating scans3924

The integrated source repairs shared differentiation paths used by tracked floating scans: gradient descriptor admission, incoming-reference accounting, binding release, mutation admission, F64 accumulation and the private cumprod NaN operand order. The original source proof retains all 40 whole-body inverses, 17 explicit parent hooks, the 18-function private mathematical module inverse and the other 3,828 unchanged parent bodies. All 800 canonical names remain selected; the eight selected-body changes retain their complete inverses. The two subsequent audit repairs also have complete source, projected-source, unit and builder inverses.

The [original strict31 source and dual-cold-build record](../tools/current_runtime/scan3924_namespaced_strict31_v3/) preserves the complete original32 partition and its namespace correction. The [actual31 carry](../tools/current_runtime/scan3924_existing31_carry_v1/evidence/actual-v1/) reproduces all 111 original moves and the two additional whole-function placements. The first independent checker rejected legitimate private names shared by core and rng03; the corrected checker assigns the core one namespace and the auxiliary modules separate namespaces, rejects four real duplicate controls, and executes the original ABI, SSA, dependency and capacity checks.

The later public audit failures were in two different tails. The F64 dtype audit still used the older view-admission path; its explicit scan-state path reduced 16 failing observations to eight. The remaining eight were rank-5 F64 leaf views: `to_view_audit` still called the older rank-at-most-four leaf-view geometry check. The [rank-5 repair](../tools/current_runtime/scan3924_rank5_view_audit_v3/) first applies the existing complete `scanad3845_view_state` validator, retaining every earlier check and the entire original leaf-view fallback. It adds one unit03 import and leaves every other 3,923 function body unchanged. The final projection has 3,720 definitions, 31 units, 31,898 external calls and 870 calls of remaining capacity under the original 32,768 limit.

Both [Primary](../tools/current_runtime/scan3924_rank5_view_audit_v3/evidence/primary-complete-paired-v1/) and [H](../tools/current_runtime/scan3924_rank5_view_audit_v3/evidence/H-complete-paired-v1/) completed two independent cold builds. All 128 original compiler/linker processes exited zero; no objects were reused. All 66 product paths, byte counts, modes and SHA-256 digests agree across the two hosts. The four images have SHA-256 `e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603`. Every original fourteen-resource limit and 1,200-second phase budget is retained. The interrupted earlier Primary build remains a separate incomplete execution.

The [complete fixed480 Primary run and original pure25 replay](../tests/floating_scan_autograd480_v1/rank5-primary-v3-full480-v1/) now pass. All 480 cases produce 5,976 snapshots, 40,656 public frames, 928 successful backwards and 16 expected Saved errors. All 83,664 original fields match the frozen reference exactly, with zero missing snapshots, observation failures, replay failures or audit failures. All 25 rejection controls pass. Native execution took 114.718671 seconds and pure replay 12.105916 seconds under their original 1,200-second supervisors, with natural exit zero, complete streams and no forced cleanup. The reference was not resampled.

The complete archive contains 3,445 originals, 74,804,643 original bytes and 2,416 unique contents. Its 134 committed parts reconstruct every original report, native image, request, response, per-frame ledger, process record and fixed reference. Independent restorations verify the complete gzip CRC/EOF, all original bytes/modes and every one of the 40,656 frames. This qualifies this exact Primary image for fixed480; the fresh portable3924 build and its public regression gates retain their own physical identities. The [older3920 failure](../tests/floating_scan_autograd480_v1/evidence/complete-raw-replay3920-v1/), the original3924 audit failures and their intermediate repairs remain preserved.

### Original35 successor execution

The [original b689 successor run](../tools/current_runtime/original35_retain800_profile_v1/evidence/original35-baseline-complete-terminal-small-v1/) terminated with failure after traversing all35 groups. It executed13798 of the required16365 cases, with19 passing groups and16 failing groups; all_suites_executed is false. The full555424-byte controller report,158914-byte stdout and every terminal/stream record are preserved. The separate61MB qualification file and complete raw-session archive retain their own publication status.

Several original failures occurred before native execution, including missing bridge dependencies and an obsolete direct-body identity for the AsStrided16 state header. The [AsStrided16 successor adapter](../tests/current_runtime_asstrided_header_v1/) retains the complete original worker, qualifier, 16-case population and references while adding the actual constructor and four-part header-domain proof. Each repaired group uses a new actual run on its explicitly bound image.

The [typed ReLU776 successor](../tools/current_runtime/original35_typed_relu776_successors_v1/evidence/native-actual-small-a6ce-v1/) has an actual successful run on the separate b689 image: 776 cases, 22,104 frames, 76,215 assertions, 5,753 Owner snapshots, eight mapping reads and 559,727 exact bitwise elements. The original 90 protocol controls and four allocation refusals are retained; four unary and three factory successor controls are explicit. The complete 85,018-byte pure qualification and both complete supervisor stream layers are committed. Full original native/outer report archival is being completed separately. The [two earlier Generator131 source admissions](../reports/original35_retain800_profile_v1/generator131-owner-source-original-failures-v1/) remain actual failures with complete reports; their original 131 numerical cases were not executed by those failed attempts.

Results from the historical canonical800 run and separately repaired finite groups retain their own source, image and input identities. Their counts are not summed into a new whole35 PASS.

### Floating cumprod3844

The [3844 HIA source derivation](../tools/current_runtime/float_cumprod3844_v1/source-package/derive.py) preserves every other 3,839 whole function body in the fixed3840 parent. It adds four complete helpers, retains the old integer kernel and routes F32/F64 through the existing typed storage and stride primitives. Both floating dtypes accumulate in binary64; F32 results narrow at each output position while the accumulator remains binary64. Scalars preserve their original word and empty inputs retain their full shape semantics.

The original greedy partition produced32 units and failed the unchanged31-unit boundary. The [complete partition repair](../tools/current_runtime/whole_function_partition_repair3844_v1/) preserves every function body and full original unit inverses, moves whole functions, and reapplies the unchanged capacity packing algorithm to the refined dependency order. The resulting31 units contain30,931 external call sites under the original32,768 bound. The [actual paired build](../tools/current_runtime/float_cumprod3844_v1/evidence/paired-native-actual-v1/) independently repeats projection, original partition, repair, every complete grammar/ABI/SSA gate and both cold builds. All66 products match in complete bytes and modes. No image, stack, unit or process bound was increased.

The [actual native90 comparison](../tests/float_cumprod_public90_v1/evidence/native3844-actual-v1/) executed90 native processes and3,184 public frames. All450 snapshots and6,300 original fields match the separately frozen PyTorch reference exactly. Cases cover every axis of ranks0–4, empty inputs, transposes, storage offsets, noncontiguous and zero strides, signed zeros, infinities, NaN payload order, signaling NaNs, subnormal rounding, and F32 overflow/underflow recovery with a binary64 accumulator. Each result survives release of all source tensors, and each case finishes with a successful public ownership audit and clean native exit.

The [complete fixed-reference archive](../tests/float_cumprod_public90_v1/evidence/complete-fixed-reference-v1/) preserves all23 original files and27,108,882 bytes, including whole before/after custody inventories and every original reference observation. Primary independently checked the full XZ stream, original per-file bytes, modes and integer identity metadata and restored the entire population. The old3838 floating rejection run remains preserved: all90 requests return the original status7 without changing their inputs. Its180 input snapshots and2,520 fields match the same reference before execution.

The [complete3844 physical admission](../tools/current_runtime/float_cumprod3844_v1/complete-admission-v1/evidence/actual-v1/) now passes in 501.40899215918034 seconds under the original1200 budget. It rechecks all3710 physical inputs, every original14 resource limit, the complete original3840 parent admission, full projection inverses, all31 units, all66 product pairs and64 compiler/linker records. The standalone child records zero process and Torch-import attempts. Its full report is 9,835,129 bytes / `328f2ed454426c09ee8f16868bc21fb153d293d71b12514972d2a848085b58b1`.

The [complete native90 archive](../tests/float_cumprod_public90_v1/evidence/complete-native-originals-v1/) retains all1803 originals from both complete90 runs and the earlier failed parent run. Primary independently restored all6,281,383 bytes and reconstructed every one of the5198 successful request/response frame pairs; all72 original failed-run process records remain intact. The [unchanged Tensor21 regression](../tests/native_python_tensor3844_v1/evidence/H-actual-v1/) and public native example also pass on this exact admitted image. The product client now exposes the native cumulative commands and untracked strided construction, while preserving the F32 transpose gradient route. Its [complete178-file archive](../tests/native_python_tensor3844_v1/evidence/complete-originals-v1/) independently reconstructs all23 native sessions and359 frames. The one additional frame relative to the3838 execution is the F32 transpose dtype query.

Grad-tracked cumprod still requires its autograd implementation. Public cold-build integration, the remaining original whole-runtime groups, accelerators and all17 complete subsystem gates remain outstanding. Older image numerical qualifications remain tied to their own executions.

### Storage growth after an allocation refusal

The [original24 MiB execution](../tests/cumprod3844_original_controls_v1/evidence/actual24MiB-release-failure-v1/) exposes a real3844 regression: the oversized concat correctly returns status3 and rolls back its whole Owner, but releasing the prior tensor also returns status3. The first descriptor page requests172032 bytes after1088 bytes of geometry. The131072-byte pool still has129984 reusable bytes at its tail; adding the entire page request makes the old capacity calculation choose524288 when262144 suffices.

The [3845 HIA repair](../tools/current_runtime/storage_growth_tail3845_v1/preparation-v1/) changes one call in `storage_capacity` and adds a read-only complete extent-table validator. Only a valid free tail discounts growth. Invalid geometry retains the original conservative request. All3843 other parent functions, trial cloning, commit, rollback and release remain unchanged. Complete grammar/SSA/call checks,1843 source capacity cases,15 malformed-table controls and430 before/after native component frames pass. The complete paired runtime build and original24 MiB resource execution remain required before this repair earns whole-runtime qualification.

### Joint3837 and the live-Saved3838 repair

The [3837 integration](../tools/current_runtime/joint3837_fill_reshape_v1/) reconstructs both complete fill/reshape source deltas and retains the full3836 inverse. Its retained800 projection contains 3,633 complete definitions and 31,560 external call sites under the original 32,768 limit. Both native builds produce the complete `c201ef5f` image with all 66 identical product pairs and all fourteen original limits.

The image passes all five unchanged optimizer matrices and the complete F64 step-word16 matrix. The [five-matrix archive](../tests/joint3837_frozen_public_matrices_v1/evidence/complete-originals-v1/) contains all 3,257 original files and 849,434,472 materialized bytes, including complete public frames, references, consumer sources and admitted native inputs. Its independent archive reader verified every complete member and mode. The separate F64 step16 [native originals](../tests/adam_step_word_f64_joint3837_v1/evidence/native-math-complete-v1/) and [pure originals](../tests/adam_step_word_f64_joint3837_v1/evidence/pure-math-complete-v1/) retain all 16 cases, 128 cycles, 3,168 snapshots, 38,016 fields, 12,744 frames and five rejection controls with zero differences.

The [actual portable3837 admission](../tools/current_runtime/joint3837_portable_admission_v1/actual-primary-J-v3/) rereads all 1,317 physical paths and completes in 190.126647965 seconds under its original 1,200-second supervisor. Equal immutable byte strings share memory only after full-byte comparison; each physical path keeps its own identity, mode and reread checks. All original source/capacity gates, 31 units, 64 compiler/linker receipts, 66 pairs and fourteen limits remain required. Both earlier SIGKILL failures remain in the published history; neither reached its original timeout nor a successful admission.

The unchanged original 84 AD comparison on 3837 records 78 passing and six failing cases with 282 differences. The six F32 failures reject public no-grad mutation while Saved edges are live. The complete graph writers increment the leaf's history counter at offset 88 and incoming references at offset 208 once per parent slot; a repeated parent in multiplication increments both twice. The old incoming validator demanded a zero history counter and refused those valid live-Saved cases.

The [3838 source repair](../tools/current_runtime/f32_saved_fill_incoming3838_v1/source-package/) adds `f32savedfill3838_incoming_valid` and changes only the corresponding metadata callee. It keeps the original census, live/gradient checks, duplicate-parent accounting and final incoming count, and requires the two counters to agree. The original validator body remains byte-identical. Complete source verification retains 3,836 unchanged previous functions, both source inverses, all 42,858 calls, the entire call DAG and the original SSA ceiling. Focused source models cover 977 census cases, 2,280 metadata cases, eight counter-writer models and nine rejection controls. Native Saved allocation and backward execution remain separate required checks.

The [fresh H3838 execution](../tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/actual-H-projection-native-v1/) independently reran the complete source, retained800 projection and direct paired native build after Primary restarted. It reproduced the full `61626007` image. Its projection contains 3,634 definitions and 31,568 external calls; all 66 pairs, 64 successful compiler/linker receipts and fourteen original limits pass. Projection took 47.974 seconds and paired native execution took 114.744 seconds under the original 1,200-second phase supervisor. The [earlier Primary build](../tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/primary-paired-native-v1/) remains preserved separately. The later complete public entry also passes current physical admission. The actual original84 run still has six failures, so this successor has no complete AD qualification.

The [public3837 entry](../tools/current_runtime/joint3837_fill_reshape_v1/portable-retain800/) now has a complete [fresh end-to-end execution](../tools/current_runtime/joint3837_fill_reshape_v1/evidence/public-entry-H-v3-actual/). It materialized all 232 immutable Git inputs and completed parent reconstruction, capture, source preparation, successor source admission, projection and guarded paired build in 495.842 seconds. Every phase exited zero with complete streams; all original timeouts and limits remain unchanged. The root Makefile exposes `native3837-retain800-build`. The earlier [Primary exit -9](../tools/current_runtime/joint3837_fill_reshape_v1/evidence/public-entry-primary-failure-v1/) and [H unit-count failure](../tools/current_runtime/joint3837_fill_reshape_v1/evidence/public-entry-unit-count-v2/) remain preserved. The latter was an entry-wrapper comparison of a complete unit list with the integer31; its sole product repair uses the list length, while retaining the full original preflight and native gates.

### Combined3836 source and retained800 build

The complete 3825 step-word delta and 3822 leaf-view AD/audit delta now form one 3,836-definition HIA source. Its independent source admission retains every previous source inverse and all original source rejection controls. The first 3,630-definition reachable projection excluded `conv_no_grad_forward` and `conv_term_forward`, both required by the original canonical800 membership gate. The retained800 adapter preserves the unchanged original projector, adds those two complete original bodies and verifies both full projection inverses. All five original projector controls and six adapter controls remain active.

The resulting projection is 11,423,800 bytes, SHA256 `8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2`, with 3,632 definitions and no missing original800 member. Its 31-unit plan uses 31,533 external call sites under the unchanged 32,768 limit. The largest planned unit has 6,993 instructions under the original 7,000 planning boundary. Both complete native builds retain all 14 original limits, all 66 identical product pairs and all 64 successful compiler/linker processes.

The [complete read-only admission](../tools/current_runtime/combined_scalar67_ad3836_v1/evidence/retain800-complete-admission-v1/) checks all 654 physical inputs and the entire source, projection, preflight, partition, object-stack and native-product evidence. It executes neither Torch nor a new native program. Its first retained800 version failed while replaying an original negative control because the adapter closure variable was absent; the v4 correction reconstructs that original closure and retains the failed execution, the whole source inverse and every original rejection control.

The public `native3836-retain800-build` entry has independently reconstructed the same `b689e489` image from a fresh committed checkout. Its four actual phases restored all complete inputs, composed the source, ran preflight and performed both cold builds. The [portable entry](../tools/current_runtime/combined_scalar67_ad3836_v1/portable-retain800/) also exposes `native3836-retain800-reproduce`, restoring all fixed references before running the entire five-matrix procedure. The [actual fresh public reproduction](../tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-reproduction-retain800-actual-v1/) completed that command in 740.924 seconds with authoritative exit zero and complete streams. Both fresh native images reproduce the same full `b689e489` bytes, and all five matrices pass. The separate [complete public build archive](../tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-make-retain800-complete-v1/) preserves all 3,387 original files and 934,572,159 bytes, with every member and mode independently verified.

### Five unchanged matrices on the combined image

The [actual retained800 execution](../tests/joint3836_frozen_public_matrices_v1/evidence/actual-retain800-v1/) passes all eleven original source/native/pure phases:

| Matrix | Cases | Cycles | Snapshots | Compared fields | Frames | Outcome |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Public48 | 48 | 384 | 9,312 | 111,744 | 37,536 | Zero differences |
| Wide8 | 8 | 64 | 1,552 | 18,624 | 6,252 | Zero differences |
| Beta27 | 16 | 128 | 3,104 | 37,248 | 12,504 | Zero differences |
| F32 step16 | 16 | 128 | 3,168 | 38,016 | 12,728 | Zero differences |
| Boundary88 | 88 | — | 3,064 | Original transaction assertions | 8,976 | All pass |

The four numerical matrices compare 205,632 original fields and preserve all fourteen tamper controls. Every native component rechecks the complete retained800 admission. Each pure comparator reports zero process and Torch import attempts. The original consumer bodies, plans, public commands, reference bytes, signed-zero policy and 1,200-second phase budgets are unchanged. Complete result and process receipts are committed; full raw case and input archival is a separate explicit package.

### Full binary64 optimizer options and mixed parameters

The [3811 complete original regression archive](../tests/adam_scalar66_powcompat3811_v1/actual-v1/) contains native execution and pure replay of the frozen matrices:

| Matrix | Cases | Cycles | Snapshots | Compared fields | Native frames |
| --- | ---: | ---: | ---: | ---: | ---: |
| F32/mixed public48 | 48 | 384 | 9,312 | 111,744 | 37,536 |
| Binary64-option F64 wide8 | 8 | 64 | 1,552 | 18,624 | 6,252 |
| Boundary88 | 88 | — | 3,064 | Transaction assertions | 8,976 |

The numerical matrices have zero differences against their unchanged fixed references. Boundary88 checks the declared transaction and refusal contracts; its extreme-counter refusals do not establish equivalence to unrestricted PyTorch step states.

### Platform power and cancellation near beta = 1

The prior correctly rounded power path and the fixed PyTorch platform power can differ by one binary64 word. Bias correction subtracts that power from one, making the difference observable in optimizer updates. The HIA platform-compatible log/exp/power path follows the required operation order and keeps the earlier correctly rounded implementation available in its original scope.

The [standalone implementation and evidence](../tools/current_runtime/optimizer_platform_power_v1/) retain the upstream MIT-licensed Arm optimized-routines attribution, complete HIA source, paired build and all 5,713 qualification inputs. Of those, 5,663 valid inputs match the frozen platform words; 50 invalid inputs are rejected. Independent malformed-input controls and a fresh portable reconstruction are recorded separately in that package.

Two full optimizer experiments demonstrate the correction:

| Fixed experiment | Old3802 field differences | New3811 field differences | Scope per image |
| --- | ---: | ---: | --- |
| Beta27, `beta = 1 - 2^-27` | 224 | 0 | 16 cases; 3,104 snapshots; 37,248 fields; 12,504 frames |
| Large F64 step, `beta = 0.9999999999362398` | 187 | 0 | 16 cases; 3,136 snapshots; 37,632 fields; 12,632 frames |

The [beta27 archive](../tests/adam_beta27_power_f64_public16_v1/evidence/complete-before-after-v1/) preserves all 562 originals and all bound inputs. The [large-step archive](../tests/adam_large_step_f64_public16_v1/evidence/complete-before-after-v1/) preserves all 597 originals and all bound inputs, including both full sources, paired products, fixed reference, complete public traffic and the original numerical failures. Its separate restorer actually reconstructed every byte and mode.

The large-step test initializes optimizer state through a real update, obtains the existing scalar `step` through the public accessor, fills it to 3,845,639,950 and executes a real update at 3,845,639,951. The observer and pure reader check held Tensor identity, the fill's single Version increment, all snapshot fields and every saved command. The source was frozen before native execution. Five negative controls reject altered packet, ledger, tensor and fill observations. The numerical comparator executes neither native code nor Torch.

The unchanged large-step plan, reference, observer body, wire reader and comparator also pass on [joint3815](../tests/adam_large_step_f64_public16_v1/joint3815-v1/). Its admission reconstructs the whole source delta, verifies both complete builds and checks all 66 product modes on both sides.

### Floating-point step boundaries on HTOPT067

The new HIA step path consumes the actual post-add F32/F64 scalar representation. Bias correction no longer converts that value through a u32 integer exponent. The complete 3811 source inverse and old HTOPT064/065/066 contracts remain preserved. The [complete 3825 cold archive](../tools/current_runtime/optimizer_scalar67_step64_v1/evidence/complete-actual-native-v3/) retains all 1,225 original files, all compiler/linker inputs and outputs, both native builds and the earlier failed compile diagnostics. It has been independently restored and verified.

| New boundary matrix | Cases / cycles | Snapshots / fields | Frames | Actual outcome |
| --- | --- | --- | ---: | --- |
| F32 scalar steps at 2^24 and 2^32, F64 parameters | 16 / 128 | 3,168 / 38,016 | 12,728 | Exact agreement; complete original reference, native frames and pure replay archived |
| F64 scalar steps across 2^32 and at 2^53 | 16 / 128 | 3,168 / 38,016 | 12,744 | Exact agreement in a fresh H execution and strict replay; original reference and complete execution receipts preserved |

The [complete F32 result](../tests/adam_f32_step_boundary_public16_v1/evidence/native-success-v2/) compares 6,352 F64 words and 576 F32 words. It preserves five independent tamper controls and a pure reader with zero process or Torch import attempts. The complete archive contains 185 original files and 16,343,651 bytes. Its separate [reference archive](../tests/adam_f32_step_boundary_public16_v1/evidence/reference-originals-v1/) retains all ten original files, all eleven original provenance predicates and equal full before/after custody reports.

The public F32 state is filled to 16,777,215, then a real optimizer update reaches 16,777,216. Later additions retain that rounded value while Version advances. Public fills to 4,294,967,296 likewise retain the F32 value through real updates. None gradients preserve every observed field. State identity, gradient reuse, group addition and normal release checks are unchanged.

The first F32 consumer incorrectly put dtype zero in opcode204's Scalar-kind field. Its [complete failed run](../tests/adam_f32_step_boundary_public16_v1/evidence/invalid-scalar-kind-native-v1/) is retained. The corrected consumer sends kind4 and the exact binary64 Python-float input; the original runtime converts it into the target F32 scalar. The observer and saved-traffic reader preserve whole-file inverses. No expected tensor, arithmetic comparison, frame count or runtime body changed for this correction.

The [F64 reference and execution history](../tests/adam_step_word_f64_public16_v1/evidence/complete-actual-reference-v1/) preserve the actual zero-difference terminal, all ten complete reference originals and the exact hashes of the previously observed native/pure reports. Primary disconnected before those native per-frame files were archived. Their historical success is recorded separately from complete recoverable native evidence. A [fresh H native execution and complete strict replay](../tests/adam_step_word_f64_public16_v1/evidence/H-reproduction-complete-strict-v1/) subsequently reproduced all 38,016 fields with zero differences. It has its own actual process identity and fresh original frames; it is recorded separately from the lost Primary process. Its [complete recoverable archive](../tests/adam_step_word_f64_public16_v1/evidence/H-reproduction-complete-originals-v2/) now preserves all 196 originals and explicitly joins 135 whole frozen cold inputs. Independent restoration verified every one of the 1,225 members in the original cold archive before physically restoring those 135 referenced inputs.

### Genuine F64 leaf views and held-state lifetime

The earlier full14 matrix failed while setting `requires_grad` on a genuine F64 view of an untracked plain base. The repaired runtime validates the live base, generation, Storage and Version relationships and the precise leaf-view state before accepting that public transition. The global derivative contract remains independently tracked.

The [fresh3815 public evidence](../tools/current_runtime/f64_leaf_view_joint3815_v2/evidence/complete-public-raw-v1/) preserves 1,378 original observation records and its actual independent restoration/replay. The same integrated native image passed:

| Matrix | Result |
| --- | --- |
| F64 genuine leaf-view wide8 | 8 cases, 64 cycles, 1,552 snapshots, all 21,728 original14 fields, 9,756 frames, zero differences |
| Storage164 | 164 cases, 9,094 frames, 25,164 checks, native and pure replay pass |
| Mixed48 genuine leaf views | 48 cases, 384 cycles, 9,312 snapshots, all 130,368 original14 fields, 58,560 frames, zero differences |

The raw public evidence archive explicitly identifies its included receipts. Full ELF/object preservation belongs to the corresponding separate cold-build archive. The earlier reset-lost 3815 raw output was not used as recovered evidence: the source, dual build and original tests were actually run again.

The [mixed48 complete raw archive](../tests/adam_mixed48_public14_joint3815_v1/evidence/complete-raw-v1/) preserves all 415 original files and complete pure replay. The [four older matrices on 3815](../tests/optimizer_joint3815_regressions_v1/actual-v1/) also pass all eight native/pure phases: public48, wide8, beta27 and boundary88. Their unchanged mathematical comparisons contain zero differences.

### Genuine leaf-view differentiation and audit

The new 3822 source permits clone/add/mul through validated genuine F64 leaf views and preserves their real untracked ancestors. The extension invokes the original complete leaf-view predicate, retains the existing numel bound, and leaves Saved creation, mutation-version checking, graph checks and gradient arithmetic unchanged.

The 3821 diagnostic exposed a separate audit failure after successful backward execution: its dtype audit accepted only the older view-state encoding. The 3822 fix routes that rejected state through the complete required-gradient leaf-view validator. All previous accepted paths and errors remain present, with the entire previous function retained.

The [complete corrected diagnostic](../tests/f64_leaf_view_ad_public_diagnostic3815_v1/evidence/audit-corrected84-complete-raw-v1/) records all 84 cases, 3,132 frames and 492 snapshots. All 42 F64 cases complete their finite forward/two-backward or actual Saved-mutation refusal paths; untracked ancestors, every public audit and normal release succeed. Six F32 opcode201 fill refusals remain in that unchanged diagnostic. Its finite analytic checks do not substitute for a full fixed-Torch AD comparison. A separate [original 84 fixed-reference plan](../tests/f64_leaf_view_ad_public84_v1/) preserves all cases and defines 504 snapshots, 72 successful backwards, twelve real Saved errors and all fourteen Tensor fields.

### Complete public3838 build and observed AD result

The [full public3838 execution](../tools/current_runtime/f32_saved_fill_incoming3838_v1/evidence/public-entry-H-v2-actual/) successfully executes all eight direct phases from 333 fixed Git files in 1156.4775087768212 seconds. Both physical admissions, all 31 units, 66 pairs, 64 compiler/linker receipts and the fourteen original limits pass. Its full current admission report is 3,289,351 bytes / `306f292f4e938e139e42d2cc5136ba3a997f6a32390350520e320e47a73724a7`. The complete 65-record archive preserves 6,289,952 original bytes and passed an independent whole-byte, mode, gzip CRC/EOF restoration.

The [actual original84 strict result](../tests/joint3838_public84_reshape36_v1/evidence/AD84-actual-strict-failure-v1/) records 78 PASS and 6 FAIL. Every original case and expected value remains fixed. The six failures occur in F32 mul-self Saved mutation: ordinary graph references and Saved retention contribute separately to the shared strong count. The [independent complete diagnosis](../reports/f32_saved_fill3838_independent_diagnosis_v1/) reconstructs both real Saved-slot writers and all non-Saved retention writers. A legitimate pair of Saved slots gives graph count 2, Saved count 2 and strong count 4; allowing only a zero Saved count continues to reject the operation. The successor must identify every live Saved slot while still rejecting genuine child views and other hidden non-Saved references. The current source/build qualification does not close these runtime failures.

### Saved-reference3840 actual original84 closure

The [actual original84 result](../tests/saved3840_public84_reshape36_v1/evidence/actual-public84-v1/) passes every original case and expected byte on the3840 image: 84 cases,504 snapshots,7056 fields,3198 public frames,72 successful backwards and12 real Saved errors, with zero differences. All18 negative controls remain active. Each of the six earlier F32 mul-self cases now completes the original public mutation, increments Version exactly once and receives the expected status6 from backward. Source, native and strict phases all exit zero; the durable outer authority reports succeeded, exit0, complete and synced. The3837/3838 failure records above remain the historical results of those unchanged images.

The [original36 reshape strict comparison](../tests/saved3840_public84_reshape36_v1/evidence/actual-reshape36-strict-v2/) now passes on the same3840 image:24 positive cases,12 exact refusals,179 complete native snapshots and942 frames. The160 fixed-reference snapshots match all2240 fields exactly; the refusal checks retain126 atomic fields and all21 negative controls reject. The earlier pure gate used a3838 source-identity pin. Its four complete source-binding edits have full inverses; the successful correction rereads the existing native observations and fixed reference without rerunning either. The original failed gate remains archived. Subsequent84/36 runs on3844 require their own complete execution records.

### Public native Python session

The standard-library [native client](../bindings/python/) and [public example](../examples/native_session.py) have completed their [actual3838 exercise](../tests/native_python_session_v1/evidence/H-actual-v1/) against the full 61626007 native image and its complete current admission. Four independent native test sessions retain 48 exact request/response pairs: F32 square/sum/backward, whole-frame rollback and malformed-body recovery, an exact 1 MiB request with 262,120 original F32 words, and 32 serialized requests from four Python threads plus an audit. The public example adds one session/frame. All five native processes close with clean EOF, exit 0 and unchanged executable bytes.

The complete archive preserves 43 original files / 2,203,445 bytes and passed independent whole-byte, file-mode and gzip CRC/EOF restoration. This establishes the public command transport and these executed cases. Complete PyTorch Python/C++ object semantics, original84 and original35 remain governed by their separate acceptance contracts.

### Python Tensor objects with native computation and gradients

The [Tensor client](../bindings/python/) exposes actual native handles, metadata, value reads and gradient Tensor bindings. The [21-case native exercise and public example](../tests/native_python_tensor_v1/evidence/H-actual-v1/) pass on the admitted 3838 image: 358 complete frame pairs across 23 clean native processes. The native phase takes 5.397 seconds and the example 0.604 seconds in this observed execution.

The finite exercised surface includes F32/F64 arithmetic and gradients, exact F64 payload import, full-width int64 and bool data, default/retained backward, seeded gradients, real gradient assignment/clearing, strided views, clone/detach, reductions, Linear/MSE, explicit F32 SGD, multi-frame reads and concurrent callers. Host-side code formats requests and Python return values; the numerical, derivative and ownership operations execute in HIA. The [complete 172-file archive](../tests/native_python_tensor_v1/evidence/H-actual-v1/complete-originals-v1/) preserves all 1,360,119 original bytes and all 358 frame pairs; independent restoration verified complete bytes, modes and gzip CRC/EOF. The full frontend subsystem remains HOLD.

## Remaining implementation work near the active candidate

1. **Tracked floating-scan public integration.** The unchanged480 matrix and all25 rejection controls now pass on the exact e9ae image with complete originals archived. Finish the fresh portable3924 public command, bind its new physical inputs, and repeat the original Tensor21, forward90, AD84 and reshape36 regressions on that image.
2. **Whole-runtime successor qualification.** Complete the remaining source/owner adaptations, including Generator131, and run the complete35-group contract on the eventual shared successor image. Preserve the original b689 19-pass/16-fail result and each subsequent finite run separately. Retain the required1124-case/1175-session F64-view gate and its own complete execution.
3. **Public entry integration.** The3844 complete public command and all819 original execution records are now qualified and archived. The3845 public command has completed successfully; finish the independent full physical-record archive before promoting its entry. Carry numerical qualifications only through their own explicit same-image runs.
4. **Storage and broader AD semantics.** Preserve the original strict Storage8 six-pass/two-fail observations and the complete32-case flag experiment while finishing initialized-output, unused-capacity and alias-write contracts. Higher-order/forward AD and tracked reshape remain independent open requirements.

### Current execution recovery

After Primary went offline, the [H recovery record](../reports/primary_offline_H_recovery_v1/) independently restored all 1,225 complete 067 cold originals and every byte/mode into new physical paths. The exact Git checkout, recovery requests, original control streams and authoritative successful H terminal receipts are preserved. New native runs use separate outputs and fresh evidence. The fixed Torch reference environment and its original lock/custody remain separate from these restored compiler inputs.

## Full-contract blockers

The authoritative [full acceptance ledger](../compatibility/full-acceptance.json) freezes 2,590 native declarations, 688 derivative declarations and all 17 subsystem gates. None of the complete subsystem gates is closed. The following requirements remain broader than the scoped CPU work above.

| Gate | Remaining complete contract |
| --- | --- |
| `module-abi` | Complete public Tensor ABI, signatures/effects, foreign resources and module/resource graphs |
| `storage-lifetime` | External/device allocation, concurrent strong/weak ownership, custom deleters, arbitrary alias paths and durable restore |
| `dtype-layout` | All dtype promotion/conversion modes, ranks, dense/sparse/compressed/nested/quantized/complex layouts and devices |
| `native-schemas` | Every complete frozen declaration, generated overload and required backend/dtype/layout variant |
| `views-mutation` | General strides, offsets, overlap, alias history, out/inplace variants and all mutation/error semantics |
| `autodiff-transforms` | Complete reverse/forward/higher-order differentiation, hooks, custom functions, checkpointing, batching and functional transforms |
| `frontend-dispatch` | Python/C++ objects and exceptions, schema dispatch/meta execution, overrides, contexts and extension registration |
| `neural-networks` | Module/parameter/buffer trees, train/eval state and all functional, attention, recurrent, convolution, pooling and normalization modes |
| `optimizers` | All optimizers/schedulers, state dictionaries, serialization, groups and capturable/differentiable/backend modes |
| `rng-determinism` | Complete generator algorithms/state, distributions, device streams, determinism and reproducibility contracts |
| `serialization` | Save/load and state dictionaries, tensor/storage alias restoration, formats and compatibility |
| `accelerators` | CUDA/ROCm/MPS/XPU execution, allocation, kernels, streams, events and numerical/error behavior |
| `distributed` | Collectives, distributed autograd, DDP/FSDP/DTensor and process/failure semantics |
| `compiler-export` | Graph capture, export, decomposition, symbolic shapes and compiler execution contracts |
| `data-pipelines` | Dataset/DataLoader/sampler, workers, shared/pinned memory, collation and lifecycle behavior |
| `platform-packaging` | Supported operating systems/architectures, installation, extension ABI and release packaging |
| `final-integration` | Complete source-bound end-to-end qualification of all declarations, derivatives and subsystem contracts |

These are implementation and qualification requirements. A larger function count or a passing finite suite cannot change their status by itself. The [canonical800 procedure](current-runtime.md) and [historical complete run](../validation/current-runtime800/native-execution-20261208/README.md) retain the 35 groups / 16,365 cases and separate 1,124-case / 1,175-session F64-view gate as the established full-matrix baseline.
