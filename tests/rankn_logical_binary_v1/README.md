# Native rank-N logical AND, OR and XOR qualification

This package is the complete actual-Torch/native gate for the independent
`60024` protocol in `tools/current_runtime/rankn_logical_binary_v1`.
Its fixed runtime contains 2,544 HIA functions. The exact 2,537-function parent
restores through the production composer's complete inverse; the old comparison,
minimum/maximum, copy, clone and logical-reduction entry points are retained.

## Current qualification

The complete fixed gate **passed on the final cumulative CLI image**: all
1,269 fixtures and 3,807 actual Torch/native calls, comprising 3,792 successful
Bool results and 15 expected broadcast errors. It compared 1,514,514 result
elements and checked 93 graph-input cases, 36 inline F32 leaves, 60 retained
views, 27 same-input cases and nine extra output-first calls.

All 37 protocol/transaction refusals, 30 retained historical gradient-domain
refusals, 1,274 stale-input rollbacks, 15 genuine allocation failures and 15
smaller recovery calls passed. The 82 native sessions completed with exit zero,
full stream EOF and empty stderr: 12,153 frames and 16,363 complete Owner
observations. The formal actual reference took 97.96 seconds; the complete
native process took 137.32 seconds and allocated 157,138,944 output bytes.
See [the compact qualification](evidence/result-v1.json).

The two independent cold builds produced exactly the same source and ELF.
The actual deterministic partition contains **46 fresh units**. An auxiliary
receipt initially assumed 45 and refused after the complete native binder had
passed; that original read-only refusal remains preserved. Its successor checks
all 46 exact unit names. No HIA, compiler input, formal numerical or Owner
predicate changed to obtain these results.

The exploratory oracle completed 916 fixtures, 2,748 primary logical calls and
5,496 additional actual diagnostic calls. Every primary result matched the
complete actual result after explicit common-dtype conversion. In 72 primary
queries, converting each original operand independently to Bool first produced a
different result. All observed logical output bytes were canonical 0 or 1. These
observations establish the implemented conversion order; the native gate still
compares complete literal output snapshots against separately collected actual
Torch outputs.

The production source, all original-source derivations, the fixed population,
complete gzip readback of the exploratory inputs, and command-line help have
passed source-level checks. The 144 new scalar fixtures match all 432 exploratory
input pairs byte for byte. An initial native-build preflight was refused before
starting the compiler because the declared free-space threshold was unmet; that
refusal remains a separate record.

## Fixed identities

| Item | SHA-256 |
| --- | --- |
| Complete parent source, 2,537 functions | `a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a` |
| Complete logical source, 2,544 functions | `7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e` |
| Complete native ELF, 9,523,200 bytes | `7ac28346edef60e064a6ededc3ecc3c9b4088d5590473dedb879b06eddce62b5` |
| Formal actual observation gzip | `8ffe3401e66fa321118b7c1bb80c91e6cce24f15c9568586306aea5b5302b1c3` |
| Ordered 1,269-case population | `4cb1888649db12ca9d8886e4f73048eefdb8b6d7ad982361fd340371d723d90c` |
| Complete original 1,125-case population | `562a43998f8da7a4548927520cc94649b593d9aa60d6b3d4f3acefd1b23b2eaf` |
| Exploratory actual observation gzip | `f917cc26cf21ea96749c39d7d251c496e6003d8a8682b96bc17a119470d7c11a` |

## Protocol and numerical domain

The record is eight unsigned words:

```text
[60024, 1, action, left_tensor, right_tensor, 0, 0, 0]
```

Actions 1, 2 and 3 are `logical_and`, `logical_or` and `logical_xor`.
The admitted dtypes are F32, Bool, I64, F64, F16 and BF16, including every ordered
mixed pair, rank-zero tensor promotion and broadcasting through rank 64.
Every result is a fresh Bool tensor with independent Storage and Version and no
gradient edge. Existing admitted F32 gradient leaves, views and clones remain
unchanged; the new operation does not detach or alter those input graphs.

Common dtype is selected first. Any native conversion occurs before each value
is tested against zero. NaNs therefore test true, positive and negative zero test
false, and every nonzero physical Bool byte is interpreted as true. A tiny F32
rank-zero value can round to zero when the other dimensioned input selects F16;
this case must follow common conversion before truth evaluation.

No Python-scalar overload, `out=`, in-place operation, GPU execution, additional
dtype, or new differentiable logical result is claimed.

## Entire fixed population

The gate executes all 1,269 fixtures and all three actions: 3,807 actual calls,
3,792 successes and 15 broadcast-domain errors. The first 1,125 fixture inputs
are the complete frozen comparison population. Only their action list changes;
restoring that list reconstructs the whole original ordered population and its
hash. The additional 144 fixtures cover both operand orders for all 12 distinct
floating dtype pairs, with rank-zero positive/negative zero, positive/negative
minimum subnormal and positive/negative signaling NaN words.

The input groups are:

| Group | Cases |
| --- | --- |
| `all-36-conversion-boundaries` | 36 |
| `all-36-left-stride2` | 36 |
| `all-36-rank0-categories` | 144 |
| `all-36-right-gapped` | 36 |
| `all-65536-raw-bool-pairs` | 3 |
| `all-noncanonical-bool-bytes` | 12 |
| `broadcast-refusals` | 5 |
| `channels-last-and-channels-last-3d` | 24 |
| `conversion-before-iterator-geometry` | 144 |
| `deterministic-wide-raw-bit-inputs` | 2 |
| `empty-broadcast-identities` | 24 |
| `every-16-bit-input-word` | 4 |
| `every-dtype-every-rank` | 390 |
| `gradient-leaves-all-targets` | 72 |
| `retained-gradient-view-and-clone-inputs` | 18 |
| `retained-transposed-input-roots` | 24 |
| `same-gradient-clone-input-twice` | 3 |
| `same-public-input-twice` | 24 |
| `scalar-tiny-and-nan-before-truth` | 144 |
| `signed-zero-nan-vector-prefix-tail` | 100 |
| `singleton-extreme-strides` | 24 |

The complete population includes 93 differentiable-input cases, 36 explicit
inline F32 leaves, retained views and independent clones, same-handle operands,
all 65,536 physical Bool pairs, all 16-bit input words, vector-prefix/tail sizes,
gapped and inner-stride-two inputs, channels-last layouts, empty outputs and
broadcast refusals.

## Original predicates and additional controls

`native.py`, `gradient.py`, `controls.py`, `reference.py`, `binding.py` and
`run.py` load their complete frozen comparison producer, check its full source
hash, apply a finite literal specialization, and prove a byte-for-byte inverse.
Every specialization records its exact original and derived hashes. The complete
existing mixed graph/noAD Owner decoder is reused without any body change.
The actual reference collector preserves every original input, identity,
independent output, graph and surviving-output observation.

Native result checks retain physical bytes, logical bytes, shape, strides,
offset, dtype, the full 84-word descriptor, public handles, storage, versions,
private geometry, complete global owner populations and transaction rollback.
The gradient harness observes hidden parent chains as well as public leaves,
views and clones. Nine extra calls drop Bool outputs before their same-handle
clone sources; every original graph and input word must remain unchanged.

The fixed controls require 37 protocol/transaction refusals, including actions
0, 4, 6 and the maximum unsigned word; malformed options are checked before
handles. All 30 original `60018` and `60022` differentiable-input refusals remain.
Five allocation stages each exercise all three logical actions under an actual
24 MiB child address-space limit: left cast, right cast after left, result after
both casts, same-dtype result and a differentiable left cast. This is 15 genuine
allocation refusals followed by 15 smaller successful recovery calls. Recovery
does not claim that the identical large request subsequently succeeds.

## Reproduce

Use the locked Torch interpreter without resolving its virtual-environment
symlink. The collector itself sets AVX2 and single-thread execution, acquires
`build/strict-oracle.lock`, records the actual loaded member identities before
and after, and retains complete process streams and gzip EOF.

```bash
python -I -S -B tests/rankn_logical_binary_v1/collect_reference.py \
  --python /path/to/torch-reference/bin/python \
  --output /fresh/logical-reference

python -I -S -B tests/rankn_logical_binary_v1/run.py \
  --binary /path/to/cumulative2544/native/heptatorch \
  --build-report /path/to/cumulative2544/native/build.json \
  --parent-source /path/to/complete2537/aggregate.hepta \
  --reference /fresh/logical-reference \
  --output /fresh/logical-native
```

The native binding reads every native object and the complete build inputs,
recomputes the exact full-source composition and inverse, and repeats binding at
the end. Producer files and inherited dependencies are copied and checked before
and after execution. Each native session must finish with successful status,
complete stdout/stderr EOF and empty stderr. Any failed run retains its own
original output directory and does not acquire qualification from a later run.

The gate measures the filesystem containing its actual parsed `--output`
path. Startup requires at least 1.4 billion free bytes and 2 billion available
memory bytes; the running output-filesystem reserve is 750 MiB. The complete
native output tree is counted once per physical inode against a 300 MiB cap.
`/tmp` independently retains at least 700 MiB. Standalone build and actual
reference supervisors apply their separate 90 MiB and 40 MiB output limits.

Before the first formal execution, the v2 resource adapter replaced an inherited
`/tmp` glob with this actual-output accounting and passed `args.output` at the
three original monitoring sites. The complete v1 resource function and effective
main source restore exactly. All other nine producers are unchanged; the v1 ten
files, manifest and initial preflight refusal are retained. This is an execution
path-accounting correction before any formal reference or native run. It does
not reclassify a native failure or change any numerical, Owner or control
predicate.

## Scope of evidence

This is a bounded CPU extension. The recorded result establishes these fixed
three logical operations and their declared native input, ownership and error
populations on the exact image identified above. It does not establish complete
PyTorch compatibility or transfer older runtime qualifications to this image.

## Stored evidence and persistence

After the gate, every one of the 12,153 stored request and response frame body
hashes was checked through complete wire EOF. The unchanged Owner CAS reader
reconstructed all 9,087 unique owners and all 22,439 blocks, checking gzip EOF,
every raw block hash and each complete Owner hash. The 16,363 observations cover
11,572,347,440 cumulative raw Owner bytes. This is complete stored-byte integrity
readback, without a claim of a second independent numerical semantic replay.

The complete checkpoint and its independent index are saved in the private
Library. Public receipts identify their exact contents without exposing private
Library IDs:

| File | Bytes | SHA256 |
| --- | ---: | --- |
| `HeptaTorch_LogicalBinary2544_CompleteCheckpoint_20261216.tar.gz` | 73,296,812 | `84842c9870ddee41e46e945151cc0d25f44e88ce23a40c60c35d3d4ac3475400` |
| `HeptaTorch_LogicalBinary2544_CompleteCheckpoint_20261216_Index.zip` | 3,469,933 | `8d3a7865c9be41b24f14fc946f4810f92ab9c08983030cd089941595e619de63` |

The PAX checkpoint contains all 32,871 files and 321 directories in its recorded
source roots, totaling 318,557,823 original file bytes. It includes the complete
native raw execution, actual reference, both cold builds, all 152 cumulative
build inputs, source proofs, original preflight and auxiliary receipt refusals,
both resource-producer revisions, and all three independent root readback
attempts. The first two root attempts retain their original auxiliary wiring
failures; the final attempt checked all 82 sessions and the complete reference,
wire and Owner bytes successfully.

Every archive member's bytes, mode and identity were checked, together with the
complete member census, single gzip member, CRC and EOF. Library creation
acknowledgements, every returned xattr, the saved file IDs, and the full archive
and index hashes were then checked again. A second complete archive and original
source-tree readback passed before any cache was removed.

Only the closed native raw directory and the local archive cache were retired
after persistence. All original reports, inputs, cases, 60 captured producers
and outer process streams remain in a separate 67-file local copy. The complete
actual reference, both native builds, index, manifests and persistence receipts
remain available locally. This cache retirement does not change the recorded
qualification or any frozen production or test source.
