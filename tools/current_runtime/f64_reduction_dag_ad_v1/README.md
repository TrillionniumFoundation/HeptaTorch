# F64 scalar reductions inside the bounded binary DAG

This increment admits tracked all-element `Tensor.sum()` and nonempty
`Tensor.mean()` results as inputs to subsequent F64 add, subtract, multiply,
and divide operations. It routes their gradients through the existing
16-node worklist. Previously these ordinary compositions were rejected at
the next binary operation with native status 5.

The production successor preserves the complete component and final Linear
source from `0bbd358364a455984d73e8300c478c696668fd368a6cc52eabf7ec93ce9d10fe`.
Four whole functions change and one helper is added. All 3,800 other existing
function bodies and 28 complete compilation units and objects remain exact.
There is no Python binding change, default-image promotion, source33 admission,
or original35 qualification in this packet.

## Production identities

| Product | Bytes | SHA-256 |
|---|---:|---|
| Runtime source | 12,231,362 | `88b452663375c0975022e7e7f630ea49cf744b68500fdaab1a0110a09a9d5eda` |
| Source manifest | 6,239 | `0a4dc0307a5a4a51aba7473d9cd443a5015697475f5e7a759f5e461a83067aef` |
| Native ELF | 14,159,872 | `2cdb42d0cd1d3d72b188a27c592c0ad06c2bcbf2bc5601a4c56677c6323d6dda` |
| Actual successful build receipt | 49,355 | `3e60531f3eb132d103ff08984d4f880426fd4a7d1b921698e6ca32c2f4301e32` |

The original builder and compiler/linker are preserved. A new cold build ran
all 31 compiler invocations and the linker without reusing objects. Its 37
complete inputs have actual prelaunch and post-run physical ledgers. Every
stdout/stderr stream, all 66 source/object/image products, the complete link
request, and the independent stack/relocation inspection are in the archive.

All 14 original limits remain unchanged. The successor has 3,805 projected
functions and 32,257 external calls against the existing 32,768 limit. Unit 03
uses 7,976 of 8,192 instructions. Unit 04 remains at 256 signatures; unit 18
uses 252. The independently checked maximum stack path is 366,672 bytes and
the required stack is 370,768 bytes. Resource and complete-product readers
do not grant numerical or whole-project qualification.

## Semantics and implementation

The new worklist domain includes ordinary tracked F64 leaves, already
supported tracked views and binary nodes, and all-element scalar reduction
nodes. Reduction parents have rank 0 through 4 and at most 256 elements.
Empty sum inputs are supported. A tracked mean with an empty parent remains
outside the new binary-operand domain and its next binary use is rejected with
status 5. Existing standalone scalar-root reduction behavior is unchanged.

At most 16 distinct reachable binary/reduction AD nodes are admitted under a
binary root. Reductions consume this same bounded queue capacity. The existing
explicit dependency/readiness traversal is preserved; slot IDs are not used
as a replacement for its topology check. Existing local parent-ID validity,
Saved/version checks, owner/reference contracts, and cleanup rules remain.

| Whole function | Change |
|---|---|
| `f64dag_operand_header_v1` | Recognizes tracked sum/mean headers in addition to binary headers; later full collection performs the complete checks. |
| `f64dag_local_valid_v1` | Reuses the original scalar-reduction validator, validates the parent header, and checks the bounded/nonempty-mean domain. |
| `f64dag_step_v1` | Dispatches reduction nodes to the new reduction step while preserving the existing binary VJP body. |
| `f64binaryad_node_valid` | Keeps its public meaning as a binary-root predicate after the collector gains reduction nodes. |
| Added `f64dag_reduction_step_v1` | Reuses the existing scalar broadcast VJP, retains the original scalar seed when requested, and routes the parent contribution through the existing shared-contribution worklist. |

No duplicate sum or mean arithmetic implementation is introduced. Reductions
have no new Saved rows; the ordinary binary ancestors retain their existing
conditional Saved checks and release behavior. The complete binary-root graph
is preflighted before backward seed allocation or gradient writes. This does
not retroactively claim a new atomicity contract for the unchanged outer
scalar-reduction backward wrapper.

Axis/tuple reductions, arbitrary unary or matmul nodes inside this DAG, and
component views as no-AD constants are not admitted by this increment.
The existing component-constant rejection contract is tested explicitly.
This is a finite compatibility increment, not a full PyTorch implementation.

## Actual results, including the old failures

| Population | Actual result | Sessions | Complete wire frames |
|---|---:|---:|---:|
| Frozen new 65-case matrix on the prior `95136` image | 6 pass / 59 fail | 65 | 807 |
| The same 65 cases on `2cdb` | 65 pass | 65 | 5,030 |
| Unchanged original bounded-DAG matrix on `2cdb` | 64 pass | 64 | 8,363 |
| Unchanged component-constant rejection/lifetime controls on `2cdb` | 16 pass | 16 | 1,696 |
| Complete preserved history | 210 sessions | 210 | 15,896 |

The 59 baseline failures all occur when a tracked reduction result reaches the
next binary construction, with native status 5. The baseline report remains
`FAIL`; it is not relabelled as a successful run. The current image passes all
145 current cases. Every session has a clean exit 0, complete request and
response streams, empty stderr, and complete input-identity checks. Offline
readers reconstruct every request with the actual frozen Python client and
parse every response with the unchanged public parser.

The new fixture is independent exact `Fraction` calculus for all-element
sum/mean, right-aligned broadcasting, binary arithmetic, and the reverse chain
rule. It checks values, shapes, strides, offsets, gradient layouts, shared
parents, retained and repeated backward, valid public release orders, observed
slot reuse, the 16-node boundary, and wrong-seed/freed-Saved/stale-Saved refusal
prefixes. Finite values use the fixed `1e-13` absolute/relative tolerance; raw
F64 bytes are retained. This does not assert universal IEEE bit equivalence.
No new Torch process was run for this increment.

The archive also retains the failed source-preparation controller, the exact
trailing-newline parser refusal, and the first cold build's unit-03 refusal
caused by a duplicated emitted local name. The corrected generator checks
name uniqueness. These failures produced no qualifying executable. Earlier
capture-source metadata spelling was corrected before any native run; both
source versions and the exact patch are preserved.

## Reproduce the public evidence

From a checkout containing this namespace, use an unused output directory:

```sh
python3 -I -S -B tools/current_runtime/f64_reduction_dag_ad_v1/run.py \
  --output /tmp/heptatorch-f64-reduction-review
```

This command restores all exact original files from the public parts,
regenerates the Fraction fixture, regenerates all five whole function bodies,
materializes the complete successor under the original builder's source
checks, and compares all 50 production files byte for byte and by mode.
It then reads the complete cold products and resources and replays all 210
sessions and 15,896 frames. It starts neither the native tensor runtime, the
compiler/linker, nor Torch. Restored copies receive fresh physical identities;
the preserved producer identities are not assigned to them.

The restored candidate and toolchain are also sufficient for a separate new
cold build using the original builder. Such a new execution has its own
physical identity and receipts and does not inherit this packet's producer
qualification. `archive/index.json` and its embedded complete manifest bind
all original bytes, modes, paths, successful runs, and failed runs.

`source/` provides the compact whole-function delta, full materializer,
generator, independent fixture generator, capture, readers, and actual summary
for review without first opening the large archive. Public-entry evidence
records the actual independent restoration/replay and the complete recoverable
files produced by that verification.

## Actual public-entry custody

The producer's independent public entry completed in 14.792599336 seconds,
with exit 0, both streams at EOF, and empty stderr. The eight subprocess
stages all exited 0. It restored 2,111 original files (302,792,748 bytes) and
replayed the full successful and failed history described above.

Every file produced by this public execution is recoverable: 2,249 files and
334,257,743 bytes are bound to the main capsule or 44 new content atoms. The
separate backing-byte verifier checked all of these complete bytes and modes.
Its source, the seal source, and complete execution controls are published.
After running the public entry above, independently check this recorded
execution's backing bytes with an unused report path:

```sh
python3 -I -S -B tools/current_runtime/f64_reduction_dag_ad_v1/source/verify_public_entry.py \
  --restored /tmp/heptatorch-f64-reduction-review/restored \
  --output /tmp/heptatorch-f64-reduction-backing.json
```

This verifies the recorded complete execution; it does not assign the recorded
physical identity to new copies or execute the native runtime again.
