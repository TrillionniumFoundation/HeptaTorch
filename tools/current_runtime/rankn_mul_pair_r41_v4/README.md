# HIA rank-N pair multiplication, R41 v4

This increment implements distinct-operand F64 multiplication for the admitted rank-5 through rank-64 domain and merges converging backward contributions in an owned gradient buffer. The frozen 16-case layout comparison now passes 16/16 on the cold-built HIA image. The same image passes the 16-case error/gradient-state comparison and the original 2,130 numerical plus 14 protocol regressions.

The independently frozen 20-case shared-graph population passes 16/20. Its four failures are the rank-5 and rank-64 leaf-with-own-view and live-sibling self-multiply forward admissions. All 20 complete ownership cleanups and raw dictionary replays pass. These failures remain in the reports and raw archive.

## Implementation and source chain

The input is the qualified R41 layout-v4 source from commit `45cb00fcde579e16015183fa701f004d6b1ac804`. Its aggregate SHA256 is `3e894e6ec6ddafe4cd5892ba0d4047309c282b240331d362c26a9b94f7d58c26`.

Apply `rankn_mul_pair_r41_v3` first, then this v4 package:

1. V3 changes four complete functions: `binary`, `backward_command`, `r41_selfmul_command`, and `r41_selfmul_valid`. It adds `r41_mul_forward`, `r41_mul_backward`, and `r41_mul_pair_propagate`. The original same-object route is preserved; distinct operands use the new route only after complete parent and equal-shape validation in rank 5 through 64. Other low-rank distinct-operand operations retain their original route.
2. Four unchanged functions move from `scan3920v1_21` into the new `rankn_mul_pair_r41_v1` unit. This keeps imports acyclic and respects the original 256-signature and 64-object limits. The 3,961 other original complete bodies are byte-identical. The added unit raises the unit count from 42 to 43.
3. V4 changes only `r41_mul_pair_propagate`. When two queue contributions reach the same node, it allocates a fresh owned gradient, copies the left contribution, adds the right contribution in the original arithmetic order, checks finiteness, and retires both old scratch nodes only after success. It preserves traversal, retained-gradient capture, scattering, leaf accumulation, error paths, and cleanup. It neither overwrites a Version value nor applies a global version adjustment.

The v3 comparator exposed two alias-layout Version mismatches. Both original failed cases and complete observations are preserved. The v4 ownership change resolves both, taking that fixed population from 14/16 to 16/16.

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| V3 aggregate | 13,140,558 | `67a1b580a13bd16ec558bacf523624c17e20e977acd07c61d7ad2edd6342fecf` |
| V4 aggregate | 13,141,406 | `876a5596e3c3116680f49afcc75ad32372ea4778d921a92626669d9a6c6660aa` |
| V4 manifest | 8,168 | `eb0b8b5f83681caab1553e9e9575ff057388b3c8dd7bd2aa2002b1428a05f706` |
| V4 native image | 15,069,184 | `e5d0f17e45ecd6e79dd0f8d1d731055ee7e01b0a52b31ee8ffa8dab0f9a842bd` |

The final source contains 3,968 functions, 40,858 blocks, and 183,750 instructions. There are 32,173 external call sites, leaving 595 slots within the unchanged 32,768-site limit. All original 14 build limits and the existing ABI remain unchanged. The cold build runs 43 actual compiles and one actual link; no prior objects are reused. Independent product inspection binds all 44 process streams and all 43 objects to the exact source. The maximum stack path is 404,544 bytes; including the existing 4,096-byte reserve, the required stack is 408,640 bytes.

## Results on the exact v4 image

| Frozen population | Observed result | Evidence and interpretation |
| --- | --- | --- |
| Layout and pair multiplication | **16/16** | Actual pinned PyTorch reference; values, layouts, aliases, retained gradients, versions, lifetime and replay |
| Error/gradient state | **16/16** | All 32 repeated error events and complete state comparisons |
| Shared graph | **16/20** | Four forward admissions still fail; lifetime and replay 20/20 |
| Original numerical regression | **2,130/2,130** | 358,756 unchanged numerical fields |
| Original protocol regression | **14/14** | Original expected responses and ownership controls |
| Original32 and audit8 | **PASS** | Unchanged original observers and expectations |
| High-axis | **14/14** | Unchanged original observer |
| Independent | **16/16** | Unchanged original observer |
| Reduction | **6/6** | Existing actual-PyTorch reference |
| Domain transition | **PASS** | Explicit physical-domain migration observer |
| Original self-multiply negative population | **12/16** | Four former refusals now accept distinct operands or strided seeds; old failures retained |
| Original leaf negative population | **12/16** | Four former refusals now accept distinct operands or strided seeds; old failures retained |

The legacy run covers 2,134 transport sessions, 194,354 frames, 206,267 commands, and 2,114 saved-frame replay cases. The independent postcheck re-reads all frames, 13,031 accepted products, 26 tree memberships, and 221 inputs with complete bytes and nine identity fields. The first legacy launch failed before the observer because its copied controller lacked the adjacent supervisor adapter. That failure and the exact resource-binding correction are retained separately.

The original self-multiply and leaf populations each still fail four assertions that expected refusal. Their reports are not relabelled as passing. Separate positive-domain comparisons establish accepted operations. The previously published strided-seed positives were measured on the earlier R4 image and are not counted as new v4 executions here.

## Reproduce the exact transformations

Use an independent copy of the qualified layout-v4 source tree, including its unchanged `tools/current_runtime/build.py` and stack inspector. Each output directory must be absent. From a repository checkout containing these packages:

```sh
python3 -I -S -B tools/current_runtime/rankn_mul_pair_r41_v3/apply.py \
  --basis /path/to/qualified-layout-v4-source --output build/reproduced-pair-v3
python3 -I -S -B tools/current_runtime/rankn_mul_pair_r41_v4/apply.py \
  --basis build/reproduced-pair-v3 --output build/reproduced-pair-v4
python3 -I -S -B tools/current_runtime/rankn_mul_pair_r41_v4/apply.py \
  --basis build/reproduced-pair-v4 --output build/reversed-pair-v4 --reverse
python3 -I -S -B tools/current_runtime/rankn_mul_pair_r41_v3/apply.py \
  --basis build/reversed-pair-v4 --output build/reversed-pair-v3 --reverse
```

V3 verifies 47 forward output files and reconstructs all 46 original input files. V4 verifies all 47 files in both directions. The appliers bind complete aggregate and unit bytes, function ownership, manifests, imports, original tools, all limits, and physical file identities. Runtime results come from the separate executed cold build and observers.

With the pinned compiler and linker from the qualified input build, cold compilation uses the unchanged builder:

```sh
python3 -I -S -B build/reproduced-pair-v4/tools/current_runtime/build.py \
  --manifest build/reproduced-pair-v4/tools/current_runtime/source/manifest.json \
  --source-root build/reproduced-pair-v4/tools/current_runtime/source \
  --compiler /path/to/pinned-tools/stack-module-compiler \
  --linker /path/to/pinned-tools/stack-linker-session \
  --output build/reproduced-native-pair-v4
```

The exact executed absolute argv, tool identities, and terminal job records are preserved in `evidence/v27-source-static-cold-evidence-observed-processes.json` and the source/static/cold archive. The v4 cold-build job is `1a2a1c202a9-d253-10f76`.

## Evidence

`QUALIFICATION.json` links exact reports, source transformations, image, fixed populations, and archive identities. The `evidence` directory contains these complete compressed records:

* `source-static-cold.tar.xz`: 429 members, 23,133,720 uncompressed bytes; package sources, static round trips, cold-build records, product checks, and failed generator/resource-binding history.
* `original-seven-legacy-raw.tar.xz`: 14,671 files, 185,207,553 uncompressed bytes; original seven population records and complete successful legacy request/response streams. The compressed index and local readback receipt bind every member.
* `artifacts/current_runtime/rankn_mul_layout_r41_v1/v27-v3-raw` and `v27-v4-raw`: complete frozen layout/error and v4 shared-graph execution records.
* `artifacts/current_runtime/rankn_mul_graph_r41_v1/v27-v3-raw`: the independent graph20 actual-PyTorch reference and v3 baseline records.

All archives were fully read back. Their indexes retain original paths, byte counts, and SHA256 values. Original failed snapshots remain unchanged on the execution host. Small population reports are also available under `artifacts/current_runtime/rankn_mul_pair_r41_v4/reports`.

## Remaining scope

The four shared-graph admission failures remain open on this image. R42 gradient-query and `no_grad` composition, current public-client integration, the full F64 view population, complex184, tracked leaf/view/computed populations, original35, and source33 are not newly qualified by this increment. Their earlier results keep their original image identities. Default runtime promotion and the project's 17 completion gates remain open. This package is an executable HIA increment in the continuing rewrite.
