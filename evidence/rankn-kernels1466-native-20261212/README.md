# Retained evidence for the combined native kernels

The complete 1,466-function HIA source includes all index_select1434 operations plus six-dtype cat/stack and seven I64 unary/bitwise operations. Source SHA-256: d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180. Native image: aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0. The default profile remains integrated1409.

## Present retained results

| Gate on this exact image | Population | Independent readback |
| --- | --- | --- |
| Complete cold build | 28 fresh objects and one link | Actual source, tool snapshots, process records and final ELF retained |
| I64 unary | 1,295 inputs; 5,180 actual Torch reference calls | 4,006 original native frames |
| I64 bitwise | 2,559 input pairs; 7,677 actual Torch reference calls | 8,109 original native frames |
| Literal cross-family composition | 72 cases; 432 derived outputs; 144 late refusals | 366 frames; 504 complete Owner observations |
| Join main matrix | 3,386 actual Torch cases: 2,834 outputs, 552 errors | 10,158 frames; complete physical observations |
| Join controls and Bool supplement | 12 lifetimes, 12 actual OOMs/recoveries; 56 supplemental cases | 182 + 168 frames; complete independent replay |
| Registered source profiles | All seven profiles; three negative controls | Complete source/route checks; no numerical qualification claimed |

The integer component producers are byte-identical to the first published delivery. Both complete populations were reexecuted on this combined image after executor recovery. Their resource gates include 4 and 3 actual allocation failures, respectively, followed by small successful operations in the same process. The independent readers validate complete raw request/response records, exact reference bytes, ownership observations and rollback.

The source and initial numerical results existed before an executor reset, but local combined raw records were lost. This directory retains fresh replacement executions; it does not synthesize old pass records. Two initial recovery executions stopped because the workspace holding progress logs filled. Their actual failure traces and partial records remain in the archive. Successful replacements use different output directories. The separate [mixed archive](mixed/README.md) retains all 72 regenerated cross-family cases with elementary signed64 reference arithmetic, without claiming a new Torch run. The [complete join archive](join-complete/README.md) now retains all matrix, lifetime, resource and supplemental runs. Full split-archive restoration and all three independent readers passed. Matrix Owner bytes use exact hash-checked 64 KiB blocks; original gzip container hashes are recorded but those gzip bytes are not the compact representation. Only the bounded component gates are granted; original35/F64 and full PyTorch acceptance remain separate.

## Restore and verify

Run `python3 -I -S -B evidence/rankn-kernels1466-native-20261212/integer-build/verify.py --restore /absolute/path/to/new-restored-records`.

Each archive part is below 8 MiB. The verifier checks every part, reconstructs the exact gzip stream, and verifies the length, hash and mode of every original file. The manifest distinguishes retained files from decoded Owner bytes counted by the readers. The archive contains the complete recovered cold build, original native streams, full observed Owner blobs, the executed adapters, source-profile process records and a frozen 249-file source snapshot. Reference observations are the exact originals retained in the first [integer delivery](../rankn-integer-kernels-20261212/README.md).

The retained source-profile records are the top-level actual reports and process streams. Generated aggregates for every old profile are reproducible from their composers; this package does not claim to retain all those generated directories.

For full component replay, use tests/rankn_i64_unary/replay.py and tests/rankn_i64_bitwise/replay.py, with --native pointing at the restored corresponding records/kernels-*-recovered-v2 directory, --reference pointing at the first delivery's restored records/oracles/*-v1/reference directory, and --output selecting a new report file. Replay starts neither the HIA executable nor Torch.

## Remaining scope

These are bounded CPU/no-gradient interfaces. Full original 35-group and F64-view acceptance still require separately retained execution on this image. Full PyTorch's 2,590 native declarations, 688 derivative declarations and 17 system contracts remain open in the existing ledger. Internal function counts and finite case counts do not close those contracts.
