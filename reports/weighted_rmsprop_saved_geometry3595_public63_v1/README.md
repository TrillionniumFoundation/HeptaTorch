# Saved-geometry3595: actual RMSprop public63 qualification

The corrected Saved-geometry3595 production image passed all 63 frozen normal
RMSprop public-API cases against the unchanged fixed Torch reference. The
independent comparator decoded every saved request and response frame and found
zero differences. The first 31 cases also match both previously qualified
reference and native observations exactly.

| Bound artifact | Complete identity |
| --- | --- |
| Production HIA source | 11,610,531 bytes; `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15` |
| Production ELF | 13,115,392 bytes; `877b59840454996307adf1cce9fcbdb04907398e8de589ecf6d633ab0f56c6c7` |
| Frozen cases | 96,157 bytes; `4f19878630a3f6110ef50a3c62afbac702b80e23f13da88a518bcdcda0c440ce` |
| Original fixed reference | 2,336,574 bytes; `35f81bba5a2e5d7adafee41402fb7e88345098643b93ea6a71464f240901c27c` |
| Actual native observation | 2,418,033 bytes; `11389ceeee0619e3f287c90d3e4a3437827243db53b867e5aad8328fcdd152e5` |
| Actual strict comparison | 200,196 bytes; `ba0ac728edbe4910865f40e8c6e3963e127a91223ad1ffbc832d32e75d440d2f` |
| Complete saved-data replay | 2,550 bytes; `6b36a2df059f88c1ca396623dd01e02c7253ff4868777f8a13b9333e7b75d67a` |

## Actual coverage

| Check | Actual count |
| --- | ---: |
| Cases | 63 |
| Optimizer cycles | 314 |
| Tensor snapshots | 3,660 |
| Metadata fields | 40,260 |
| Exact F32 words | 5,908 |
| Exact F64 words | 5,390 |
| Complete public request/response frame pairs | 16,119 |
| Numerical, metadata and transcript differences | 0 |
| Prior 31-case regression differences | 0 |

Each snapshot has the original 12 public fields: eleven metadata fields and exact
logical element bytes. The retained matrix contains all earlier 31 cases, 31
F64-parameter variants, and one mixed F32/F64 parameter-group case. Its normal
CPU parameter geometry is contiguous rank 0, 1, or 2. The options, finite inputs,
None versus defined-zero transitions, group membership, lazy four-slot state,
state Tensor versions, normal public close/release behavior, and dtype traces
remain those of the frozen plan. The original 26-case mathematical fixture and
all 31 earlier public cases remain byte unchanged.

Scalar-step dtype is independent of parameter dtype. The ambient F32/F64 setting
is qualified here only as consumed when RMSprop creates a lazy scalar step;
existing state retains its dtype. The reference uses PyTorch `2.15.0+cpu`, build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2, one thread, finite values,
and the original non-foreach, non-capturable, non-differentiable profile. The
separate inventory commit is `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.

## Actual task identities and complete streams

| Task | Durable job | Outcome |
| --- | --- | --- |
| Corrected production source gate | `1a289e143a9-774e-5c73` | Actual exit 0 |
| Corrected independent paired build | `1a289e2d0f8-774e-5c84` | Actual exit 0 |
| Original fixed reference, reused byte-for-byte | `1a289979825-774e-59d2` | Actual exit 0 |
| New observer/source admission | `1a289f17fe3-774e-5d0b` | Actual exit 0; 4,750 stdout bytes; 0 stderr |
| New image, original public63 native observation | `1a289f3141f-774e-5d1b` | Actual exit 0; 8,680 stdout bytes; 0 stderr |
| Independent strict comparison | `1a289f60665-774e-5d38` | Actual exit 0; 267 stdout bytes; 0 stderr |
| Complete evidence collection | `1a28a05f107-774e-5ddd` | Actual exit 0; 467 stdout bytes; 0 stderr |
| Complete saved-data recovery/replay | `1a28a0bbcdf-774e-5e17` | Actual exit 0; 2,348 stdout bytes; 0 stderr |

All reported successful tasks have complete durable terminal receipts, launch
and request records, and both entire streams. The actual native resource report
contains 14 samples and no resource violation. The original 1,200-second child
limits and complete supervisor/resource gates were retained. The production
paired evidence contains 31 units, 100 matching products including modes, and
32 compiler/link processes per build, with 49 resource samples.

The earlier comparison launch `1a289f46fa7-774e-5d24` remains historically
**UNKNOWN**. Reconciliation found its original durable directory absent. Its
exact request digest was formally retired with an immutable future-launch
fence before the successful comparison used a fresh operation key and output
directory. The original launch, reconciliation, cancel-unknown result, formal
retirement request/result, and complete 820-byte fence are retained. The fence
SHA256 is `c21090e151b6a8e3a9a62edbbb751bb9e4a3f2ef495b3aa3449679a70a85240c`.
This does not assert a historical exit code or process quiescence for that job.
Neither the native run nor the fixed reference was repeated during recovery.

## Portable evidence and complete custody

`transport-manifest.json` binds all 58 transfer parts, their joined base64, the
2,578,382-byte gzip stream, and its 4,852,371-byte decoded payload. That payload
contains exactly 155 original UTF-8 source/evidence files, totaling 4,668,963
bytes, each with a full SHA256 and Git blob identity. The inventory also records
828 retained runtime, build, input, observer and reference artifact identities.
Whole source/image pins and the complete production source and paired-build
reports bind the tested executable.

The inner observation ZIP contains exactly 556 complete files: all original
public request and response streams, frame ledgers, process receipts and logs,
complete native/reference/comparison reports, build process observations, and
the two prior 31-case observation reports. Its complete identity is 1,094,516
bytes / `40a7593c8f56418ced5d4d8cba732f059f8380acbbca309d47cc37f82ef26c91`.

Both original fixed-environment custody files were read completely and found
byte-identical. Each is 12,636,109 bytes with SHA256
`0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92`.
Their common bytes are stored once using a complete 1,317,348-byte XZ stream,
split into 30 base64 parts inside the transport. Recovery verifies every part,
the whole compressed stream, decompressor EOF and absence of trailing data,
then creates and verifies two separate ordinary custody files. This reduces
representation duplication; it does not replace either original observation.

The actual saved-data replay recovered all 155 original files and 558 observation
files, including both custody files. It verified every file and Git blob,
rechecked the six underlying durable job gates, complete fixed-reference
custody and process gates, actual native resource/process gates and observer
manifests, and ran the unchanged numerical comparisons and public-frame replay.
The result is in `replay-report.json`; `underlying-files-manifest.json` gives
every recovered original identity. `collection-replay-control-receipts.json`
and `durable/` retain the two additional actual preservation/replay tasks.

## Reproduce the saved-data review

From a checkout containing this package, choose a fresh output directory:

```sh
python3 -I -S -B \
  tests/weighted_rmsprop_saved_geometry3595_public63_v1/recover_public.py \
  --bundle reports/weighted_rmsprop_saved_geometry3595_public63_v1 \
  --output /tmp/heptatorch-saved-rmsprop63-review
```

The recovery code preserves the complete predecessor recovery source and an
explicit full-byte inverse. It imports only the exact preserved comparator and
reads saved ordinary artifacts. It launches no native backend and imports no
Torch. Its successful replay confirms preservation and reproducibility of the
recorded observation; the original native and reference jobs establish the
execution facts.

This is the independent qualification of the corrected Saved-geometry3595 image
for this exact normal RMSprop matrix. Earlier 3583 and uncorrected Saved3595
qualifications remain in their original namespaces. The separate weighted-CE
matrices, other parameter geometries, general default-dtype factory behavior,
and full PyTorch compatibility retain their own qualification scopes.
