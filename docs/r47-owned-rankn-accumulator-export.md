# R47: complete rank-N accumulator export

Opcode 117 exports the leaf variable behind an autograd accumulator. Its earlier path passed through three low-rank gates: public-view resolution, leaf validation and final Tensor publication. This increment changes exactly two existing HIA functions to route high-rank values through their existing rank-aware operations.

`sd_accumulator_variable` first resolves the original physical public handle. Low-rank and scan inputs retain their previous public-view route. High-rank non-scan inputs use the existing refresh path. The full leaf/history/private-generation suffix remains byte-identical. `sd_accumulator_command` keeps its complete admission prefix, inlines the original finishing sequence for opcode117 and uses the existing rank-aware publisher for a nonzero result. The original zero-result/error path remains.

The full source inverse reconstructs all82 parent files; both14-file clients remain byte-identical. Two bodies add47 instructions and12 blocks. The sole new dependency is `scan3920v1_27 -> scan3920v1_25`. The64 typed modules retain4,444 functions,45,447 blocks,215,027 instructions,25,016 external calls and all14 original limits. The original64 compiler processes and linker all exit zero. Only owner27's object changes; the other63 are identical. The image `9b608102e8b0748f62d122481af1dbbac0657550347cf803301560e2305704d8` is16,769,024 bytes, within the original16MiB cap.

## Original3043 result

The unchanged observer and comparator improve from **139 to159 matching cases out of3043**, with **20 newly matching and no matched-to-mismatched cases**. Forty observations change and3,003 are identical. The original run still exits1:2,884 mismatches,5,392 differing fields,384 value observations and2,659 error observations. The remaining failures remain open.

The unchanged original full collector verifies **17,015 artifacts,480 frozen inputs,231,089 frames and12,957 complete Owner reads**. All48 native/replay children exit0, full byte replay matches, all84 descriptor words and8 Owner tables are decoded, and every batch retains the descriptor-only state after public-handle release.

The57-file source/evidence package is2,164,367 bytes. It includes complete static/cold/native/delta/readback reports, all40 before/after case records, all original controls and five original execution authorities. Raw wire/Owner artifacts remain at their original host paths and are not uploaded in this package.

The declared default source command actually exits0 at300 seconds/2GiB, job `1a2b6d896ca-d253-3c763`, nonce `01a360b64dc253b4c46c71c03811813f`, with no stdin and1364/0-byte complete streams. It reconstructs all82 sources and28 clients and verifies recorded evidence without running a compiler/native/Torch. The root reads back every Git blob and recomputes all4 directory trees. New CI invokes that same bounded source command; a GitHub Actions result is separate from the actual host CLI result.

See [source command](../tools/current_runtime/owned_rankn_accumulator_export_r47_v1/README.md), [result and identities](r47-owned-rankn-accumulator-export.json), [actual default CLI](r47-owned-rankn-accumulator-export-cli.json) and [complete upload ledger](r47-owned-rankn-accumulator-export-upload-ledger.json).

This source increment is independent of the separately published None-offset and F64 release candidates. Their composition requires its own complete original tests. Full SOURCE, full PyTorch, long-session qualification and default-runtime promotion remain open.
