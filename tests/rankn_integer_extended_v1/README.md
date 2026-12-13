# Original integer gates on complete1646

This suite executes the original integer populations on the same complete1646
native image as the new floating-point and half-precision operators.
[qualification.json](reports/qualification.json) records actual execution and independent
readback. No older image's acceptance is transferred.

| Original matrix | Opcode | Recipes | Selected operations | Frames |
| --- | ---: | ---: | ---: | ---: |
| I64 add/sub/mul, explicit C output | 149 | 2,401 | 7,203 | 7,599 |
| I64 add/sub/mul, default output | 150 | 2,559 | 7,677 | 8,109 |
| I64 six comparisons to Bool | 153 | 2,566 | 15,396 | 8,491 |
| index_select main | 154 | 3,948 | 3,948 | 11,968 |
| index_select Bool/overflow supplement | 154 | 346 | 346 | 1,049 |
| I64 sum/prod/amin/amax, one axis | 151 | 1,334 | 108,368 | 11,052 |
| I64 sum/amin/amax, axis lists | 152 | 489 | 47,694 | 16,247 |
| Total | | 13,643 | 190,632 | 64,515 |

Selected operations include expected errors. Reduction suites additionally retain
480 single-axis and 660 axis-list invalid selections. Separate resource/control
frames are recorded separately. Indexing uses the original 3,948 plus 346
population, not an unrelated 612-case gate.

## Original semantics and complete-image binding

[adapters.py](adapters.py) only changes build admission: an exact build reader,
a literal function-count check, or the corresponding reader variable.
Every whole controller has a byte-exact inverse. Every non-entry function and
class body remains identical. Original request generation, reference readers,
numerical/layout checks, lifetime/resource checks, rollback and physical decoders
remain unchanged. Original source files are never edited.

The complete build reader verifies all 31 objects, complete source membership,
compiler/linker inputs, process completion, object hashes and executable bytes.
It reports the actual 1,646-function successor identity.

| Identity | SHA-256 |
| --- | --- |
| Complete source | ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc |
| Executable | a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9 |
| Registry | db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca |
| Source manifest | 67f954758ea04d53d24b7717f68dee38f819196dac2542cc9072b68cc78f4ad9 |
| Reference manifest | 606fd853b81ac13df70c8eda745d7074bec16d2026100e39b28ef5015e421d3c |

[pins.json](pins.json) fixes 79 original/current support files. Its 75 original
files were proven byte-identical to tracked Git blobs at
fe2c639650ca0fc631c3b4d7b1a2df8c84b4d0b9. Sources, build and reference bytes
are checked again after every execution.

Opcode 149 retains its explicit C-layout contract. Opcodes 150 and 153 use the
original Torch default result, including strides and physical bytes. Default
layout failures are never converted to explicit-C comparisons.

## Reference custody and physical scope

[recover_references.py](recover_references.py) verifies the exact published Git
archive volumes and every member's normalized path, type, mode, length and hash,
then restores selected reference bytes without executing archived code.
The unchanged original strict reference readers also pass.

[reference.py](reference.py) executes the unchanged original index_select
collector/producer for both full populations. It holds the single exclusive lock
of an independent ordinary-file installation across complete before/after
verification and collection. All 12,567 fixed wheel members and 8,399 copied
Python/support files are checked, with identical installation snapshots.
Original package hashes, maps, stdout/stderr, exit and EOF checks remain intact.
The reference is CPU PyTorch 2.15.0+cpu at git
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e.

Every original request/response is replayed, and every originally archived Owner
is verified and decoded. Original selective physical scopes remain explicit:
14/172/179 binary/default/comparison matrix cases, 13 single-axis matrix batches,
222 successful main indexing outputs and all 334 successful supplemental
outputs, plus original lifecycles. The axis-list suite observes all 45,342
successful outputs. This does not claim complete archived Owner snapshots for
every case in the older selective controllers; their live input-region checks
and hashes remain intact.

Separate comparison resources retain six actual allocation refusals and six
recoveries at 24 MiB. Single-axis resources retain 16 refusals and 64 recovery
reductions at 56 MiB. Axis-list controls retain 66 frames, 53 rejected
transactions, four late failures and two allocation refusals. Indexing controls
retain 12 lifetimes and six allocation failures/recoveries. Binary matrices
retain their own three allocation failures and subsequent small recoveries.
Reader mutation controls remain separate from native runs and full replay.

## Separate historical huge-empty boundary

[focused_empty/run.py](focused_empty/run.py) retains a strict adapter of the
original 1396 qualifier and independent replay. Only complete-build admission
and successor source/ELF literals change, with whole-source inverses.

Its actual run is preserved as FAIL and contributes no successful focused gate
or additional replay frames to the main qualification. Cases A–E completed
their original checks. The historical F-trailing-zero-reverse case then expected
native construction success, but complete1646 returned status 2. The fixed Torch
reference also rejects that construction. This exposes the intentional
constructor-domain correction inherited from complete1593; the original 1396
predicate is not silently changed.

The failed original report, adapter receipt, process completion and durable
raw-record location are retained separately. A successful execution of the old
111-frame population is not claimed. The older 1383 compare_huge_empty.py is a
receipt comparison tied to an old ELF and is not counted as successor execution.
The restored all-axis 1353 reference likewise has no new native acceptance.

## Reproduce

Run [run.py](run.py) with Python -I -S -B, --profile float_half_complete1646,
--component and --mode from [adapters.py](adapters.py), and --binary,
--build-report, --reference and a fresh --output. Reader modes additionally take
--execution pointing to the exact successful native directory. The reference
path must identify the exact frozen collection in [references.json](references.json).
No diagnostic subset is admitted.

The focused program accepts the same build/reference arguments; --replay
selects its prior native directory. Native and reader reports retain actual
source identities, all literal substitutions and full original body hashes.

These are finite CPU integer gates. Other dtypes/operators, autograd,
accelerator contracts, the independent original35 gate and the complete
PyTorch rewrite remain separate work.
