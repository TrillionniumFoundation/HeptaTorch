# Complex Tensor pair verification: frozen 640 + 48 cases

The final bounded complex Tensor/Tensor implementation passed all 640 numerical cases and all 48 ordinary refusal cases against one fixed PyTorch 2.15.0+cpu reference capture. This package preserves the complete reference, four native captures, the original failures, the complete raw request/response streams, the exact comparison programs, and the project inputs read by this test lane.

The final native image is **0468134f6a0866760e8a155e1c727b567e9807fc1d0f89a4c00c3acf53f088a0**, 13,971,456 bytes. Its HIA source is **39915600f15a22da53554ac003fcef0dd2200e5fa976172ea0dc0d9f4817beaf**, 12,050,684 bytes. This is finite numerical/API evidence; source33, original35, strict producer-pair, default-image promotion, and full-rewrite qualification remain false.

## Public verification command

From the repository root, run:

~~~sh
python3 -I -S -B tools/current_runtime/complex_tensor_pair_verification_v1/run.py --output /absolute/new/pair-evidence-check
~~~

The output directory must not exist. The entry restores every archived file with its recorded bytes and mode, checks each compressed part and the whole archive, then invokes the unchanged conditional-routing v2 offline reader. The reader parses all **688 complete sessions and 33,060 frames**, checks every stored observation against the original response bytes, and recomputes all final numerical and refusal predicates. It also requires byte-identical case comparisons, wire verification, and promotion observations relative to the original final reader result. It does **not** execute a native image or import Torch.

For restoration alone, use:

~~~sh
python3 -I -S -B tools/current_runtime/complex_tensor_pair_verification_v1/restore.py --output /absolute/new/pair-originals
~~~

Restored files have new physical identities. Original device/inode/mode/link/size/time identities are retained in the inventory and original receipts. They are never attributed to restored copies.

## Scope fixed before observation

At least one operand is a complex64 or complex128 Tensor; the other is float32, float64, complex64, or complex128. Both operands have no autograd and rank 0–4. Shapes use right-aligned broadcasting: equal dimensions or a dimension of one; zero with one stays zero. Nonempty output contains at most 256 elements. Legal empty shapes include large dimensions.

Inputs include dense constructors, existing real transpose/offset/overlap views, and noncontiguous complex results produced by the established scalar operation. The fixture includes both operand orders, rank-dependent dtype promotion, scalar/matrix combinations, rank 3/4 broadcasting, output size 256, empty results, and explicit IEEE edge cases.

The 48 refusal controls use ordinary public API requests: incompatible shapes, output size 272, a real operand requiring gradients, a rank-5 real operand, or bool/int64 operands. All expect native status 5, unchanged inputs, a successful subsequent real-valued probe, successful audits, releases, and clean session closure. These are bounded HeptaTorch capability refusals: Torch accepts many of those inputs. The original Torch boundary observations are preserved rather than relabeled as matching refusals. The eight rank-5 cases in this fixture put the rank-5 real operand on the right; separate implementation-lane controls must support any broader claim.

The Python Tensor-pair selector uses operation + 256 only when a complex operand is present. Pure-real Tensor operations retain kinds 1–4. The established Python complex-scalar path is separate and retains its original operation order.

## Unchanged numerical policy

Finite component results must have the same sign and differ by at most four representable steps (ULPs). Classification, signed zero, and infinity sign must match. NaN payload and NaN sign are not compared, but complete NaN words are retained. Exact word equality is reported separately from policy conformance.

The final result contains **14,816 output components**, of which **14,723 have exactly equal words**, and **30,720 metadata comparisons**. This is not a universal bitwise-equivalence claim. The fixture contains 96 explicit IEEE cases; the separate scalar IEEE640 population is not reused as new pair qualification.

## Preserved progression

| Capture | Numerical cases | Refusal cases | Original result |
| --- | ---: | ---: | --- |
| Recovered constructor basis ff86 / source902d | 32 / 640 | 40 / 48 | FAIL, 616 failed case IDs |
| First pair candidate df29 / source01457 | 629 / 640 | 40 / 48 | FAIL, 19 failed case IDs |
| FMA + partition candidate 1d59 / source63b6 | 640 / 640 | 40 / 48 | FAIL, 8 failed case IDs |
| Shared rank-boundary candidate 0468 / source3991 | 640 / 640 | 48 / 48 | PASS |

All four original reports, unsuccessful child exits, streams, cleanup observations, and frames remain unchanged. The first candidate had eleven division cases outside the frozen comparison policy and eight rank-5 refusals returning status 7. The next candidate closed the arithmetic differences but retained those eight status-7 failures. The final shared entry guard closed that ordinary boundary.

The original four fixture/capture/reader source files are unchanged. The v2 offline reader changes only the pure-real probe routing expectation to support the corrected frontend selector and records its own identity. Its full inverse and a replay proving byte-identical first-candidate conclusions are retained. No numeric assertion was changed.

## Reference and arithmetic investigation

The one reference execution used the observed interpreter SHA256 **56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574**, Torch **2.15.0+cpu**, git revision **d0f2af8b66b20da4baa50644c0cd3f887a2eae2e**. Interpreter and module identities before/after were recorded. This does not certify the complete installed distribution or a strict original35 oracle gate.

The archive includes the exact integer/rational binary32/64 model used to inspect the eleven original division differences, all 160 frozen division cases, 76 general FMA boundary observations against the installed libm, and the pinned upstream complex-division header with its license. The models are offline reasoning evidence, not native test cases or proofs of arbitrary compiler instruction selection. The existing F64 FMA helper is not claimed to implement general IEEE FMA for every nonfinite combination; the bounded finite-ratio call domain and the general counterexample remain explicit.

## Contents and custody

The archive restores the complete original test root under **session/**. Its native captures, Torch reference, and candidate comparisons contain the original observations and full transport bytes. The **session/operator/** directory contains requests, controller sources, process terminals, and durable SDK observations. **session/offline-fma-v1/** contains the independent arithmetic models and raw outputs. **session/RUN_STATUS_v2.md** is an intentionally unchanged historical status written before the last repair.

**project-inputs/** and **publication-custody/external-input-coverage.json** preserve the project-owned external bytes actually read by this lane, including image/source/manifest/build/toolchain inputs where recorded. The separately published implementation/capacity packages own the complete cold-product proof; this test package does not claim a second build or transfer their qualifications.

The archive inventory separately declares external system/Python/Torch dependencies. Their observed identity records remain in the original test receipts; the complete installed interpreter/wheel/libm environment is not bundled and is not required for the public offline command. Missing old physical roots are not asserted to have been permanently destroyed, and restored/recovered inputs retain their new identities.

**archive.json** pins the compressed archive, inventory, and every base64 part. Publication verification receipts record a fresh complete restoration and actual execution of the public offline entry. No default image, live binding, qualification flag, or shared source input is changed by this package.
