# Low-rank half/BFloat16 to Float8: half18 increment

This package applies eleven complete HIA function edits and two matching-client
owned-graph transport guards to the exact published half17 assembly.
It reconstructs all 82 source files and both 14-file clients and checks their
complete expected identities. The canonical client and the other thirteen
matching files stay byte-for-byte unchanged.

## Recorded result and boundary

| Frozen original 318 cases | Half17 | Half18 |
| --- | ---: | ---: |
| Full-field matches | 94 | 158 |
| Cases with differences | 224 | 160 |
| Differing fields | 255 | 191 |

All 94 prior matches are retained. Exactly 64 cases gain full-field matches;
all observations outside the Float8 target family are byte-for-byte unchanged.
Within the original 96 Float8-target cases, 64 match and 32 still differ.
The whole 318-case native command therefore exits **1 for comparison
differences**, with complete logs and no execution failure or timeout.
This package does not claim that all half, view, complex, or Float8 autograd
contracts are complete.

The native run is bound to
`c377ba348a864dc0e0f5a72d551eaa4b3e62b601f66b8ba2f830e2843663a3d1`
(16,744,448 bytes). It has an actual original 64-object compilation plus link.
The recorded three batches contain 188,695 frames and 2,211 complete Owner
reads, with six clean native/replay exits and exact request/response replay.
The original comparer, 318-case membership, 1,200-second/4-GiB outer budget,
30-second request timeout, and 10-second replay timeout are retained.

## Source scope

The route is limited to low-rank half/BFloat16 sources (dtype 5/6), Float8
targets (14 through 17), and the existing ToCopy graph kind. It delegates
numerical conversion to the existing HIA `rankn_to_copy_value` helper.
The prior real conversion traces and all other whole functions remain unchanged.
The independent verifier checks routing, allocation/write order, old conversion
traces, converter delegation, ownership predicates, and three rejection controls.
No Python numerical fallback is introduced.

All original 64 units and fourteen source/build limits remain in force.
The candidate contains 4,442 functions, 45,399 blocks, 214,934 instructions,
and 24,966 external calls. Complete function, source, client, and manifest
forward/reverse material is included.

## Reconstruct and verify the records

First materialize the published `lowrank_half_integer_backward_r47_v1` parent.
Then run:

```sh
python3 -I -S -B tools/current_runtime/lowrank_half_float8_cast_r47_v1/apply.py \
  --base-assembly /absolute/path/to/half17-output/assembly \
  --output /absolute/path/to/fresh-half18-output
```

The entry verifies exact package membership and hashes, all 82+28 input/output
bytes, the original builder's static limits, all function ABIs and imports,
the full inverse, and the recorded original 318 comparisons. It executes no
compiler, native process, or Torch. Its successful exit is record and source
verification, not a new native run or full SOURCE admission.

## Preserved history

The first half18 native attempt failed during recording with ENOSPC.
Its original supervisor saw 897 stderr bytes but stored none; its logs remain
explicitly incomplete. Its full available process records and 1,499-file
partial-output identity index are preserved. It contributes no passing cases.
The successful collection uses the distinct V2 native output and stable key.

A later collection stopped when the old half17 observations path was missing.
The original 2,834,975-byte observation file was reconstructed exactly from the
published half17 XZ/Base64 record at a separate preserved path. The one-file
read relocation, original missing-file failure, and complete control inverse
are included. The old reference/comparer and observation bytes were not changed.

All listed logical records are losslessly reconstructed and hash checked.
The current 3,843 raw native Owner/wire artifacts (215,034,175 bytes) and the
earlier partial raw artifacts remain at their original host locations and are
fully indexed; this package does not upload those large raw artifact trees.
The verifier checks their recorded identities and completed collection evidence,
and does not pretend to repeat their native execution.
