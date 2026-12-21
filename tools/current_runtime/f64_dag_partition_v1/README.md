# Whole-function capacity partition before bounded F64 DAG work

This **source-only, capacity-only increment** moves 21 complete existing functions
between compilation units. The 12,123,516-byte runtime and all 3,788 core function
bodies remain byte-identical to the published complex fill successor. It does not
implement deeper F64 graphs or change Tensor behavior.

The initial seven-function proposal required five callers to move with it to
avoid a module import cycle. Nine additional whole-function moves fit the
resulting signatures under the original 256-per-unit bound. No compiler, linker,
instruction, object, stack, ABI, or runtime limit changes.

## Reproduce the source increment

From a checkout containing this namespace:

```sh
python3 -I -S -B tools/current_runtime/f64_dag_partition_v1/run.py \
  --output /tmp/heptatorch-f64-partition-review
```

The destination must not exist. The entry restores 109 complete capsule members,
including the exact basis runtime, all 31 source units, original builder, stack
inspector, compiler/linker, and recorded reports. It executes the frozen
materializer and original source checks. All 48 materialized production/inverse
files must match the producer's complete bytes and modes. The runtime, all core
bodies, all 31 original units, and manifest are reversed and checked. All 21 moved
bodies are also separately published as readable files.

The entry does not execute a compiler, native runtime, or Torch, and does not
replay raw numerical frames. Its report distinguishes new source checks from
recorded numerical receipts. To make a fresh native build with the original tools:

```sh
python3 -I -S -B /tmp/heptatorch-f64-partition-review/materialized/candidate/tools/current_runtime/build.py \
  --manifest /tmp/heptatorch-f64-partition-review/materialized/candidate/tools/current_runtime/source/manifest.json \
  --source-root /tmp/heptatorch-f64-partition-review/materialized/candidate/tools/current_runtime/source \
  --compiler /tmp/heptatorch-f64-partition-review/materialized/toolchain/stack-module-compiler \
  --linker /tmp/heptatorch-f64-partition-review/materialized/toolchain/stack-linker-session \
  --output /tmp/heptatorch-f64-partition-native
```

## Exact identities

| Item | Bytes | SHA-256 |
| --- | ---: | --- |
| Unchanged runtime | 12,123,516 | `a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5` |
| Previous manifest | 6,081 | `5ec87c3ac4139528f8b1b7277b48c1b9458f66ae14d354e4b66fa5c32291ff06` |
| New manifest | 6,102 | `9fb73f12fc6a927c6ff5e6b79041f442070c50a28efeafa07907b6bc81ed90fe` |
| Actual new image | 14,049,280 | `4931f731ddd0b12f139c3f7ef3e5546efb35aaa0d448570801095f6931200d8c` |
| Actual build receipt | 48,731 | `07d6471845016546a65ee6a39cc9eeaa827fe5de81db7fe3449d47dd2075d904` |

The parent source is the complex fill increment in main commit
`2636c6148c6d0c09496227455d03288ed25002b8`. This capsule supplies all matching
source/tool inputs; the larger fill evidence archive need not be expanded.

## Actual recorded results

These are completed ordinary producer executions. Their complete original
reports and controller stdout/stderr/terminal receipts are in the capsule.

| Check | Actual outcome |
| --- | --- |
| First seven-function partition | Source rejected: cyclic module imports; no compiler |
| Second caller-closure partition | Source rejected: units 04/19 signatures 258/265 exceeded 256 |
| Third placement | Source rejected by the unchanged signature limit |
| Final source | Full source/whole inverse PASS; 21 moves, zero changed bodies |
| Fresh cold build | 31 new objects, 32 tools; 31.1027 seconds; exit 0, both EOF, empty stderr |
| Complete product reader | All 66 products and 32 compiler/linker records PASS |
| Independent resource reader | All 31 objects, recomputed stack, 32,002 external-call relocations |
| Existing F64 depth-two matrix | 44/44 PASS; 44 sessions, 2,918 frames; fixed exact-Fraction reference |
| Existing fill reference matrix | 44/44 PASS; 1,338 frames; 5,334 exact checks against already-recorded Torch |
| Existing fill boundary/lifetime controls | 21/21 PASS; 481 frames, 360 checks |

The first publication packager also failed on a missing Python module `__file__`.
Its exact source and controller failure are retained. A new packager/directory
fixed this host-side packaging error. No numerical expectation changed.

## Capacity under unchanged limits

There are **32,002 / 32,768** external calls, including the owners support unit's
34 calls. The planner's 31,968 core-only count is not the total. Maximum decoded
stack path is 363,488 bytes; with the original 4,096 reserve, 367,584 bytes are
required against 8,388,608. The other 23 complete units and their actual objects
are byte-identical to the fill basis.

| Changed unit | Instructions / 8,192 | Signatures / 256 | Blocks / 2,560 |
| --- | ---: | ---: | ---: |
| 00 | 7,805 | 97 | 711 |
| 03 | 7,378 | 133 | 742 |
| 04 | 6,983 | 256 | 1,466 |
| 07 | 6,125 | 244 | 2,523 |
| 18 | 4,644 | 238 | 1,220 |
| 19 | 7,131 | 256 | 1,499 |
| 21 | 4,766 | 246 | 1,216 |
| 22 | 2,666 | 249 | 768 |

Unit 03 previously had 8,180 instructions: 802 are freed, leaving 814. Units 04
and 19 are exactly at the signature limit; unit 07 has 37 blocks available.

## Custody and qualification boundary

`SCOPE.json` lists the public content. The full ELF, 31 objects, link request,
raw numerical frames, and partial generated sources from failed checks remain
unchanged at `/workspace/HeptaTorch-numeric-f64-dag-v1`. They are not claimed as
included in this source tree. A separate full evidence increment is pending.

The original builder bound all 37 complete input byte strings before execution
and re-read them afterward. An independent prelaunch physical ledger for that
cold run was not collected or retrospectively reconstructed. Actual 39-input
materialization and subsequent 132-input resource inspection retain their own
before/after physical identities. Restored files have new physical identities.

No new Torch run occurred. The default image, source33/original35, ownership
proofs, and full compatibility remain unqualified. The existing third-layer F64
rejection remains unchanged and was checked as an existing boundary. The general
bounded DAG is subsequent work.
