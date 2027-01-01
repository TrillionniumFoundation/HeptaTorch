# Empty positive-stride gradient: actual HIA candidate

This isolated increment repairs a reproduced high-rank Half/BF16 empty-gradient failure with one HIA instruction. It includes complete before/after source units, an executable application entry, original interpreter/builder code, actual reports and exact inputs. Production defaults, registry, public ABI and all fourteen original limits remain unchanged.

## Reproduction and implementation

A valid empty tensor with shape [2,0,3,1,1], strides [5,7,2,1,1], zero-byte Storage and offset zero passes the original complete descriptor validator. The old backward rejects it because te_empty_contiguous insists that nonsingleton strides are canonical.

The sole HIA edit changes:

    av31:bool = compare.eq(av26,av18)

to:

    av31:bool = compare.gt(av26,av27)

av26 is the current stride; av27 is zero. All axis reads, the loop, singleton exemption, checked division and product(max(size,1)) capacity of 262144 remain. te_contiguous is the only direct caller. Its complete nonempty branch and zero-length Storage/zero-offset checks are unchanged.

The fixed runtime is 15,674,964 bytes, SHA256 917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2. The complete candidate has the same size and SHA256 c24a42acfaa059d30073dfe17d9342a3bf34867f5bbfd8e7c2c43bbe798211c8. Exactly 4,482 other complete functions and 63 other whole physical units are unchanged.

The changed physical unit remains 465,126 bytes with 93 definitions, 38 imports, 131 signatures, 553 blocks and 7,869 instruction assignments. The original instruction cap is 8,192. Counting the 553 terminators as additional instructions is not the original compiler metric.

Root independently read fixed PyTorch commit 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457, c10/core/Contiguity.h. Ordinary _compute_contiguous returns true for numel zero before comparing strides. The pinned source observation is in review/. This supports the newly admitted bounded positive-stride domain; unrestricted PyTorch empty-tensor parity is not claimed.

## Executable application entry

From a complete fixed original source tree containing manifest.json, runtime.hepta and units/:

    python3 controls/APPLY_CANDIDATE.py --baseline-root /absolute/original-source --output /absolute/new-candidate-source

Run from this package directory. The output must be new. The entry verifies the exact original builder, manifest, runtime and before/after function bytes. It invokes the original full64 source checker, writes the complete runtime plus all64 units and a new manifest, then invokes the same original checker on the complete output. It checks the full bidirectional source relation, all ABI/import/export/call counts and all fourteen limits. It starts no native process.

This application entry was actually run on Mac and passed; actual/apply-full64/APPLICATION_REPORT.json and H_ACTUAL_RECEIPTS.json preserve its result. It is not an unexecuted patch sketch.

INPUTS.json binds the existing official ZIP transport parts needed to reconstruct the complete original runtime, manifest and all64 physical units. Their installed location is reports/current110-fresh-origin53040658054-complete-v1/original-zip-transport/. The original full64 checker also ran independently through CHECK_SOURCE64.v2.py, passing in 1.798568 seconds.

The first source-check controller wrote its files one directory too deep and failed. Both controller versions and its actual terminal failure remain preserved. The corrected checker changes only output/source-relative paths; no HIA or limit was changed.

## Original-VM functional result

The original interpreter is unchanged: Git be8f6ebdd2f7eed5d037abc773f4ba2374912f0e, 7,092 bytes, SHA256 35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c. No production callee is cut, mocked or replaced by a host implementation.

The complete six-case cohort covers dtype5/6 (Half/BF16) crossed with ranks5/17/64. Original HIA initializes each Owner, constructs the wire tensors, enables the leaf and creates its retained view. All six old backward calls return zero/status2 and change only the error word. All six candidate calls create a real valid empty gradient at version1. Repeated backward retains that same gradient node and advances its version to2.

The successful whole cohort took39.111569 wall seconds and38.972203 CPU seconds under the unchanged90CPU/120wall and20,000,000 source steps per VM instance.

Version1 of that complete cohort timed out at the120-second wall alarm during the final repeat backward; five cases had completed. It remains FAIL. Its report, terminal streams and full final failing trace are retained. Version2 changes only the output directory and observer gzip level9 to1. The original VM, complete six-case cohort, assertions and budgets are identical; no splitting into smaller runs occurred.

## All five callers and149 controls

The complete runtime census identifies five direct te_contiguous callers. The149-case original-VM batch passed in33.119227 wall/32.796052 CPU seconds:

| Controls | Cases |
|---|---:|
| Canonical empty baseline | 1 |
| Every axis of public base/view/seed, stride words2^63 and2^64-1 | 30 |
| Real gradient/inline-gradient/momentum baselines | 3 |
| All axes of those three roles with both high-bit stride words | 28 |
| tb221_contiguous baseline and explicit signed-bound rejects | 11 |
| Invalid rank/dtype/geometry identity,size,incarnation,reserved fields/liveness/Storage/Version/offset | 45 |
| Whole Owner header baseline and truncated Owners | 14 |
| Actual private-entry load-bounds first traps, exact exception stacks | 10 |
| Nonempty contiguous/noncontiguous cases, never entering the changed helper | 2 |
| Capacity edge/over-cap/INT64_MAX/zero nonsingleton/preserved singleton-zero cases | 5 |

Both private gradient and momentum role fixtures come from real unchanged HIA allocation/retain operations. The public and role invalid cases reject before the changed helper, with identical whole old/new state and complete recorded observations. tb221_contiguous retains its explicit positive/INT64_MAX checks. Complete direct callers and surrounding leaf/view validators are frozen in source/CALLER_SOURCES.json.

These149 controls are finite. The ten first-trap controls do not prove every malformed byte buffer. The private helper retains descriptor-validity preconditions and is not presented as a standalone public metadata validator.

## Platform and remaining qualification

All actual runs here used the configured Mac operator host.90-second RLIMIT_CPU and120-second controller alarms applied. Mac rejected RLIMIT_AS; the reports mark AS enforcement and Linux cgroup enforcement false. Observed peak RSS was654,475,264 bytes for the successful six-case cohort and84,787,200 bytes for149 controls. This does not grant a Linux2GiB admission.

No original native compiler/linker ran for this candidate. No SOURCE/Core gate, production default change or registry change is granted. The full64 report preserves the original native builder entry/tool pins; complete native object, machine-image, stack and existing resource checks remain pending.

## Core-delivery evidence boundary

This core increment contains all reports, actual controls, complete changed sources, two recorded Owner fixtures, raw H terminal/stream receipts and the full final failing trace. Remaining complete trace bodies are being transferred separately.

On Mac the exporter has already verified all485 original gzip bodies, totaling650,541,600 decoded bytes, and retained them byte-for-byte in a513-file archive. It checked complete gzip CRC/ISIZE/SHA/EOF, the whole XZ stream and every tar member. The archive is16,119,924 bytes, SHA256 a2a752264233634757f5e07d08ea4749ea830693b0d28ede6790073614077549. The full archive index and actual exporter receipts are included.

Complete Git transport of that archive is still pending at this core ledger. The index does not replace those bodies. A subsequent evidence-only delivery will close the archive transport without rerunning any model.
