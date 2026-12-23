# SGD NaN operand order — pinned Torch CPU successor

This package reconstructs a small native successor to the published SGD IEEE v2 and F32 input-codec packages. It changes two whole HIA functions in owner unit 24:

- r43_sgd_fill_v2: the effective-gradient weight-decay loop.
- r43_sgd_add_tensor_v2: the existing momentum-buffer and parameter-update loop.

The aggregate remains 4,068 functions, 42 units and 20,608 external calls. All 14 compiler/linker/stack limits, public ABIs, function positions, owner assignments, imports, exports and call sets are unchanged. All other 4,066 native function bodies and every byte of the active 14-module codec client are unchanged. The transform adds 80 SSA instructions without adding a call or a helper. Reconstruction writes complete physical 60-file source and 14-file client inverses.

Expected native image: 15,413,248 bytes, SHA-256 1dc464822ae3557992061fbd218bed815a70610c06e6a3c92efcdc0fd0ff0d1c.

## What this fixes and what the scope means

The earlier codec-qualified image passed 68 of the fixed 96 IEEE scalar cases. Its remaining 28 mismatches came from NaN payload and operand priority during SGD axpy operations. The native scalar helper consistently preferred a gradient NaN. The pinned Torch CPU build uses a different priority in particular vector and tail portions of contiguous add/add_.

The transform uses tensor element count and logical element index. It does not inspect case identifiers, fixed test values, specific NaN payloads, or the 96-case population. It first computes the original native value and then changes the selected result only when alpha is a NaN and the corresponding position prefers alpha. The fill path also requires that weight decay is actually active. Finite and infinite alpha values retain the original result bit for bit.

The observed rule is:

| Dtype | Vector prefix | Remaining tail |
| --- | --- | --- |
| F32 | Complete groups of 16 prefer the gradient NaN. | Complete groups of four prefer alpha; a final remainder of one or two prefers the gradient; in a remainder of three, only its last element prefers alpha. |
| F64 | Complete groups of eight prefer the gradient NaN. | A one-element remainder prefers the gradient; remainders of two through seven prefer alpha. |

This is an emulation of the actual pinned Torch 2.15.0+cpu AVX512 behavior. CONTRACT.json binds its exact Torch git revision, Python version, CPU capability and build configuration. The public acceptance entry verifies those bindings before testing. This is a qualification for the exercised contiguous elementwise paths. Other CPU kernels, Torch builds, strides and layouts are not claimed by the NaN payload diagnostic. The HIA implementation does not dispatch on the executing host's CPU capability.

## Evidence and acceptance

The unchanged original controllers execute all 64 scalar cases and all 96 IEEE cases, comparing complete observations, original error behavior, owner tables, and fresh native request/response replay. The original eight training cases use actual forward/backward and checkpoint restart; gradients are not assigned by those tests. The 52 composition cases preserve their original population, numerical comparison and replay predicates.

An additional independent diagnostic covers both dtypes, lengths 1 through 40, 12 distinct finite/quiet-NaN/signaling-NaN operand patterns, and both add and add_: 1,920 observations. Its original Torch worker is rerun. The native worker observes the corresponding HIA effective-gradient fill or existing momentum-buffer add through actual SGD, with literal raw tensor import, complete ownership checks and a fresh exact wire replay for each observation. This diagnostic compares the selected elementwise result; full SGD state trajectories are covered by the unchanged 64/96 controls. The 1,120 NaN-alpha observations also have a separately preserved mathematical rule comparison.

A passing public acceptance requires all five groups on the single newly cold-built image: 64/64, 96/96, 8/8, 52/52 and 1,920/1,920. These results do not establish full SGD or full PyTorch closure. The earlier original-18 aggregate failures, v1 56/64 report, pre-codec 38/96 report, codec-era 68/96 report and Python 3.14 baseline factory 20/28 report remain preserved. Published parent evidence is referenced with exact package pins; new audit bundles contain the current qualification and the complete old 68/96 report. Raw owner/wire frames remain intact under their recorded complete file inventories rather than being duplicated inside this source package.

## Exact published dependencies

The package uses the complete frozen contents of these namespaces, verified by their index and every member:

| Dependency | Namespace | Published commit |
| --- | --- | --- |
| F64 training 58 files | tools/current_runtime/f64_training_dag_r45_v1 | 3343a51 |
| wire3 / Complex leaf 170 files | tools/current_runtime/cumulative_wire3_complex_leaf_r46_v1 | b814ed43578c30c1931000aa8421d0c10fe5bcdb |
| cumulative F64 training 140 files | tools/current_runtime/cumulative4068_f64_training_r46_v1 | cc364e6c9199fd01da0ac87f8df9d79dcf147f3c |
| SGD IEEE v2 100 files | tools/current_runtime/sgd_ieee_scalar_r46_v2 | 97310b782ad5232586c58193e1b92c39bf68adbf |
| F32 NaN codec 36 files | tools/current_runtime/f32_nan_codec_r46_v1 | 3a4fb84dffb89ffe45f1f38143b69fc737070840 |

The pinned complete 4,065-function source and client base are also required for the existing parent reconstruction chain. Their complete maps are checked transitively by the unchanged published parent entries. No historical native image is executed to reconstruct sources.

## Public entries

Use Python with -I -B -S and assertions enabled. Supply the externally recorded INPUTS.json SHA-256 from the delivery handoff. Each output must be a new directory.

reconstruct.py takes:

- --base-source and --base-client14: the exact complete 4,065-function base.
- --codec-package, --sgd-package, --parent-package, --wire3-package and --training-package: the five namespace directories above.
- --output and --inputs-sha256.

It executes the published codec reconstruction chain, applies the two complete before/after functions, verifies every source/client byte, writes both complete physical inverses, and checks the source graph.

build.py takes --source, --client14, --compiler, --linker, --output and --inputs-sha256. Use candidate and client14 from reconstruction. It cold-compiles all 42 units and links once. It verifies all 43 real process receipts and all 46 complete products against CONTRACT.json, including the exact native image. Objects are never reused.

run.py takes --native, --source, --client14, --sgd-package, --codec-package, --wire3-package, --training-package, --torch-python, --output and --inputs-sha256. Use the newly rebuilt image and its accompanying build.json. It verifies the complete source, client, cold build and products before rebinding only approved paths/image pins in the original controls. It executes all five groups and retains every process stream, request, plan, report, owner snapshot and wire replay.

evidence.py takes --inputs-sha256 and optional --output. It verifies all package members and every member of each lossless evidence archive. An output directory restores their exact bytes. It does not execute archived contents.

The full portable entry invocations, process authorities and final content inventory are recorded in the delivery handoff. No Git refs are written by any entry.
