# Saved-record recheck: strict weighted F64 MSE plus F32 L1

This opt-in packet preserves the complete standalone weighted-F64 development
history (N) and the final combined weighted-F64/L1 qualification (J). Its public
entry restores scientific originals and runs their original saved-request,
saved-response and comparison readers. **It does not execute the native image,
Torch, a compiler or a linker.** These are new saved-record checks of earlier
native captures, not new native numerical runs.

The final J capture contains **1,320 main cases / 1,321 sessions / 161,526
frames**, plus the separate frozen diagnostic **9 cases / 9 sessions / 309
frames**. Including the diagnostic, the total is **1,329 / 1,330 / 161,835**.
Those totals describe the frozen populations below. They do not establish full
PyTorch coverage, unrestricted tensor sizes, a new default backend, or closure
of the 17 full-contract gates.

## Run the public entry

Use Python 3.12 and the complete restored scientific records from these two
published predecessor packets:

| Dependency | Fixed namespace tree | Manifest SHA256 |
| --- | --- | --- |
| nn_weighted_mse_loss_v1 | dd27901b3d38b88b9cc11c07b7daee8359c0deb2 | deac0337ea044cd2b5b79ba2cbdf093151f21f28209b9d95c9d28dbbfe34f957 |
| nn_l1_loss_v1 | 635daf8697f4ec891972b8cbcdc22438ac2953fc | b97130046a9ad9abe4f70ee799e8f493c60bef59441be9e18340e976ed99b59b |

The predecessor manifests contain 32,703 and 17,380 logical files respectively.
Their complete manifest bytes, the ancestor file bytes and the modes of files
actually consumed are checked before use. Existing restored outputs can be
reused. All output directories supplied below must be absent.

~~~sh
python3.12 -I -S -B tools/current_runtime/nn_weighted_mse_f64_l1_v1/run.py \
  --weighted-restored /absolute/weighted-output/restore/restored \
  --weighted-manifest /absolute/weighted-output/restore/manifest.json \
  --l1-restored /absolute/l1-output/restore/restored \
  --l1-manifest /absolute/l1-output/restore/manifest.json \
  --output /absolute/new-f64-l1-saved-record-check
~~~

The entry restores **27,751 logical files / 1,133,374,412 bytes**. The fixed
scientific manifest is 29,301,180 bytes with SHA256
c51e48e36d78b29af81e1a78e9d2fdbfd1f13ed82c7d979b9b55c34e6d5928d3.
The archive carries 5,814 new content atoms totaling 381,813,861 bytes; the
remaining contents are obtained from exact predecessor records. All atom
members are read in full. Every logical file is written as an independent
regular file, its complete bytes and mode are checked, and its new nine-field
physical identity is recorded separately from historical identity metadata.

The public execution index pins each source and transport part with SHA256 and
Git blob OID. The entry checks complete packet bytes and nine physical fields
before and after execution. It also rechecks every fully restored scientific
file after all readers finish. Child processes retain argv, timeout, stdout,
stderr, exit code and both EOF observations. Expected failures in original
comparers remain expected failures.

## Final J populations

| Frozen population | Cases | Sessions | Frames | Comparison policy |
| --- | ---: | ---: | ---: | --- |
| Weighted F64 MSE | 173 | 173 | 23,215 | Exact finite, infinity and signed-zero words; original NaN class checks |
| Unweighted F64 MSE | 93 | 93 | 8,426 | Original bounded comparison policy, including its existing ULP allowance |
| F32 L1 | 410 | 410 | 52,561 | Original frozen F32 policy |
| Weighted F32 MSE | 173 | 173 | 23,221 | Original frozen F32 policy |
| Current twelve-module regressions | 308 | 309 | 38,571 | Original axis, MSE and load-state policies |
| Separate frozen eleven-module regressions | 163 | 163 | 15,532 | Original DAG, reduction, RNG-successor and targeted policies |
| Separate diagnostic | 9 | 9 | 309 | Original frozen layout diagnostic |

The first five populations and the diagnostic share the final twelve-module
frontend and J image. The 163 cases retain their separate frozen eleven-module
frontend population. The entry verifies these bindings rather than replacing
old clients with the current frontend. The extra session comes from the
existing load-state cross-session case.

The strict weighted-F64 fixture is a bounded population: ranks 0 through 4,
with input, target and broadcast output within the original 256-element
contract. The unweighted 93-case comparison policy is not retroactively
replaced by the new strict weighted policy. The Torch references, plans,
observers and comparison programs are preserved; no reference is recaptured.

L1 remains qualified through explicit APIs in these fixed captures. Its frozen
nn.py does not place L1Loss in __all__. This packet makes no claim for L1 star
imports or later mode/export work.

## Complete retained weighted-F64 history

| Saved run | Passed / cases | Frames |
| --- | ---: | ---: |
| N baseline | 3 / 173 | 7,568 |
| N candidate v1 | 62 / 173 | 11,951 |
| N candidate v2 | 153 / 173 | 22,956 |
| N candidate v3 | 156 / 173 | 23,215 |
| N candidate v4 | 171 / 173 | 23,215 |
| N candidate v5 | 173 / 173 | 23,215 |
| N candidate-v4 unweighted F64 | 93 / 93 | 8,426 |
| N candidate-v5 unweighted F64 | 93 / 93 | 8,426 |
| N diagnostic | 9 / 9 | 309 |
| J weighted F64 | 173 / 173 | 23,215 |
| J unweighted F64 | 93 / 93 | 8,426 |
| J L1 F32 | 410 / 410 | 52,561 |
| J weighted F32 | 173 / 173 | 23,221 |
| J diagnostic | 9 / 9 | 309 |

The 14 history runs contain 2,091 cases / 2,091 sessions / 237,013 frames.
Each has its actual original execution request, native capture, wire record
and comparison output. Original failed IDs and complete comparison differences
are checked byte for byte. Failed source/build attempts and earlier independent
reader failures are also retained in the scientific inventory.

N and J each add their own 471-case saved-record regression check. Across all
historical and regression executions, the public entry checks **3,033 cases /
3,035 sessions / 345,219 frames** through 66 original Python reader/comparer
workers. These execution totals include repeated historical populations and
are not a count of distinct new PyTorch features.

The original axis093 incorrect policy still produces 121/122 and exit code 1;
its explicit corrected successor produces 122/122. Neither expected outcome
is rewritten. The pre-existing historical old-RNG18 custody gap remains open.

## Separate source and product checks

Both native images have 14,422,016 bytes:

| Image | SHA256 | Exact independent input closure |
| --- | --- | ---: |
| N | 122a6292b186d630658415c77d3490ca400f7c1ac39ee07dda05d28a19241630 | 303 |
| J | 84b87353c3ce2c70fd58c7391de351cc1a183b14347c6143de555b208eddadf0 | 341 |

Each product reader checks all 31 source units, 32 recorded cold tool
executions, 66 products, 37 cold inputs and the unchanged 14 limits. It checks
complete runtime/unit/manifest inverse transformations and all 175 whole
function moves. The original non-main checker functions and constants remain
unchanged in the portable derivatives. Complete before/after sources, explicit
replacements and inverse patches are included.

Relative to the frozen fusion basis, N has 16 changed bodies, 4 added bodies
and 3,825 unchanged bodies. J has 17 changed, 4 added and 3,824 unchanged
bodies. Both contain 3,845 bodies. J adds the exact three L1 changes to N;
the full parent relationship is checked independently. The number of external
calls is 32,658 for N and 32,656 for J, with respective remaining headroom
110 and 112. All original resource limits stay fixed.

The final J frontend profile binds _functional.py at 14,590 bytes /
5308d8392c8f9ba3288015ce0682b72263444348c642f0278c3658fb852da7b3,
nn.py at 52,556 bytes /
62bf9b16ba186a689c6c0874c327f54a2b57557b5be481c3181eb77685346ccb,
and _tensor.py at 53,911 bytes /
f7aefc3f38d77a262c221a2b4c2ceba158d0046471f77d81025cd04b638d0868.
All twelve module pins are preserved in the original profile.

Products are checked as a separate source/build-correctness gate. The product
readers explicitly say that their checks are not numerical qualification.
Historical cold and independent identity metadata is verified against its
original ledgers. Fresh restored-copy identities are measured independently;
new copies are never claimed to possess historical inode or timestamp values.

## Provenance and historical boundaries

The seven complete original science roots are bound by their fixed inventories.
The exact external file ledgers are also retained and checked. Directory
references in those ledgers are kept as metadata; merely naming a directory
does not claim that every file under it was an execution dependency.

The selector's first failure is preserved. Two old RNG-successor18 origin
ledgers name retired /workspace paths. Each has 30 entries: 28 have matching
bytes in the current frozen packet, while the old nn.py and old profile.json
are predecessor metadata whose bytes differ from the currently rebound
copies. Both old ledgers, all path classifications and the original failure
remain intact. The actual N/J execution ledgers are checked separately.
No retired path or historical physical identity is claimed recovered.

A second selector failure exposed the old8 ledger's alternate seven-field
spelling (device/inode/mode/links/bytes/mtime_ns/ctime_ns). The successor
explicitly maps all seven fields to their corresponding stat names and checks
every value; no identity assertion was removed. Both failed selectors and
their complete successor sources remain available.

The portable product adapters also retain their first failed invocation and
its exact correction. Earlier restored-input copies need not be duplicated:
their full recorded identity/terminal metadata is retained, and the exact
303/341 original input closures are restored for this new check.

Private operator SDK envelopes are held separately. Public scientific files
contain the complete scientific records and normalized publication evidence,
without private routing or operator launch envelopes. This packet changes no
default selection and leaves all 17 full-contract gates open.
