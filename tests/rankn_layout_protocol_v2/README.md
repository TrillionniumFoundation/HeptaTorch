# Native60021 chained-layout qualification

This gate executes the original1,692 fixed chained-AsStrided recipes from
[`rankn_strided_chained_layout_v1`](../rankn_strided_chained_layout_v1) against
the migrated60021 native implementation. Every expected value and state comes
from the unchanged actual-Torch collector. The new package adapts the existing
chain native/readback gates with complete source inverses and inserts the
previously qualified detached-alias mutation sequence.

The complete native gate and its strict raw replay both passed on the exact2484
image. The final receipt is [`result-v1.json`](result-v1.json).

| Check | Complete observed result |
| --- | --- |
| Fixed cases | 1,692 |
| View constructions | 3,816 |
| Successful backwards | 6,768 |
| Gradient clears | 1,692 |
| Shared-Version mutations | 822 |
| Successful-prefix rollbacks | 13,098 |
| Stale-handle refusals | 13,098 |
| Actual mismatches | 0 |
| Native frames | 60,584 |
| Complete Owner observations | 92,184 |
| Rollback frames, including lifetime controls | 26,220 |
| Original files completely read back | 105,903 |
| Complete raw Owner bytes read back | 64,438,828,416 |

Native execution took618.1 seconds; pure readback took391.2 seconds. The first
8-case diagnostic and its raw replay also passed. The native source was unchanged
through all these runs. A separate unchanged argmin/argmax gate passed all766
cases and7,242 actual queries on the same ELF, confirming the existing60017 ABI
remains functional alongside60021.

## Fixed scope

The population covers F32 ranks5–64, chain depths2/3/4/8, cross-rank links,
transposes, gaps, zero strides, positive and conservative overlap, shifted
offsets, empty intermediate/output dimensions, multiple zero axes and skewed
overlap. The original input population SHA-256 is
`967ed0f5c71cee4e9610d30fac977fcf0cda8357316652a867db28baec6f73e9`.

There are3,816 view constructions,6,768 backward calls and822 detached-alias
mutations. The fixed backward sequence retains the graph twice, clears the leaf
gradient after the second call, then executes twice without retention. All
original view/root geometry, physical and logical bytes, Tensor/Storage/Version
relationships, gradient values and gradient accumulation identities are checked.
Every forward, backward, clear and mutation prefix is followed by a malformed
command to verify complete Owner rollback before its successful execution.

The gate also retains only the last public view in three additional controls,
including depth8 overlap and an empty intermediate. It checks privately retained
ancestors, the actual first VJP, inaccessible released public handles and complete
final reclamation. These are additional native reachability controls; they do
not claim separate actual-Torch lifetime execution.

The native source and full cold build are bound before and after execution:

| Artifact | SHA-256 |
| --- | --- |
| Complete2484 source | `3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6` |
| Native ELF | `8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919` |
| Exact logical2462 parent | `c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69` |
| Exact historical2414 parent | `140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7` |

The complete source is freshly recomposed using the original22 mathematical
bodies, the namespace migration and exactly two wire constants. The compiler,
linker, all44 objects, all process streams and complete link request are checked
against the physical native image. No ancestor qualification is transferred.

## Preserved predicates

The entire original `execute_step`, Runner, command/geometry packers and case
selector remain byte-identical. The complete chain physical Owner decoder is
unchanged, including all84 descriptor words, immediate graph-parent references,
true-root edges, complete Storage/Version counts and private-gradient ownership.

The native sequence inserts the original detached alias constructor before
enabling leaf gradients and the original scalar-fill opcode204 before backward.
Every state also reads the alias and verifies its full bytes, flags, distinct
Tensor identity and shared Storage/Version. Identity continuity uses the original
comparison helper. Numerical comparisons retain exact bits without tolerances
or NaN waivers.

The strict readback replays all recorded requests, replies and complete raw
Owners through those same predicates. Its Replay, inventory and JSON-line
definitions remain the literal original ones, with unchanged CAS verification.
It executes neither HIA nor Torch and requires all original evidence files to
remain unchanged through complete replay.

## Bounded reference reading

The actual collector completed all1,692 constructions and6,768 backward calls
with no errors. It checked the entire fixed official Torch2.15.0+cpu wheel and
all12,567 immutable installed members before and after execution, with AVX2 and
one intra-op/inter-op thread.

The eager original reference reader exited137 while materializing the full
206,569,349-byte expanded JSON population. That failed attempt is retained;
memory pressure is a suspected cause, not an independently established diagnosis.
`stream_reference.py` changes only the reader's materialization strategy and
validation dispatch. Its exact inverse restores every original reader byte.
The complete original row validator runs unchanged in batches of at most8 rows;
its counts accumulate globally. The original full-file hashes, gzip footer,
complete fixed recipe order, unique1,692-case census, actual identity checks and
final aggregate predicates remain mandatory. A lazy indexed sequence returns
each verified original row to the native gate. No expected field is rewritten.

## Reproduction

```sh
python3 -I -S -B tests/rankn_layout_protocol_v2/collect_reference.py \
  --python /absolute/path/to/fixed-torch/bin/python \
  --wheel /absolute/path/to/original-fixed-torch.whl \
  --lock /absolute/path/to/strict-oracle.lock \
  --output /new/absolute/reference-directory

python3 -I -S -B tests/rankn_layout_protocol_v2/run.py \
  --runtime /absolute/path/to/layout2484/native/heptatorch \
  --build-report /absolute/path/to/layout2484/native/build.json \
  --native-sha256 8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919 \
  --reference /absolute/path/to/reference-directory \
  --output /new/absolute/native-test-directory

python3 -I -S -B tests/rankn_layout_protocol_v2/replay.py \
  --native /absolute/path/to/native-test-directory \
  --runtime /absolute/path/to/layout2484/native/heptatorch \
  --build-report /absolute/path/to/layout2484/native/build.json \
  --native-sha256 8cb576ed678d6d27c56667c3abfd5b8136c5797bbba566e02df5cc72108ea919 \
  --reference /absolute/path/to/reference-directory \
  --output /new/absolute/readback-directory
```

`--case` selects exact existing identifiers for diagnosis; such a run is labeled
partial and cannot claim full-population execution. Complete transcripts and
Owner blocks are retained outside Git as execution checkpoints. Only compact
receipts and source are published; private Library identifiers are excluded.

This package does not claim retained nonleaf gradients, create_graph, mixed
graph operators, arbitrary root layouts or new out-of-memory qualification.
The default runtime and full-PyTorch completion status remain unchanged.
