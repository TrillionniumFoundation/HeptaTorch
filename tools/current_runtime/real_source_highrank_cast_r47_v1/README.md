# Real-source high-rank cast guards

This isolated increment starts from the complete `22c589de` source and changes exactly three HIA functions. It enables the existing high-rank cast and complex-to-real gradient paths for tracked F32/F64 parents while retaining descriptor, shape, Owner, storage, version, and graph checks. It adds 24 pure integer/boolean instructions, with no new blocks, calls, imports, helpers, or client changes.

The original source gate passed in 31.744697 seconds under the observed 180-second, 2-GiB cgroup. All 64 units, original 14 limits, ABI/DAG, SSA capacity, declaration uniqueness, and complete 82+28 forward/inverse checks passed. The bounded model compares all original 120 forward cases and 360 backward outcomes and gradient metadata with the frozen reference: 4,733 controls, including the four original expected seed errors. Its allocation and conversion cutpoints are explicitly synthetic; no compiler, native process, Torch run, or actual Owner execution is claimed.

## Rebuild

Run `python3 -I -S -B materialize.py` with the arguments in `ENTRY_CONTRACT.json`. Supply the full parent22c assembly and index, the exact original41fa runtime, and a repository containing the six pinned HIGH196 donor files listed in `DEPENDENCIES.json`. The entry executes the original source controller unchanged. It permits only explicit file/provenance path relocation, checks complete input identities, and verifies all 110 resulting file contents against the recorded endpoint. Output lives under `<fresh>/source/`. The wrapper itself has no execution claim in this frozen package; subsequent execution records are separate.

## Population and retained evidence

The package preserves the original344 census, low224 selection, high120 selection, exact120 cases, and full120 reference. The shared low224/high120 layout function is checked in both application orders with both exact inverses. Low224 is not applied to this candidate, and the source proof does not qualify all344 native cases.

All original source-stage receipts, the bounded-model V1 failure, V2 success metadata, and exact controller lineage are retained. V1 stopped because its model primitive preimage still expected an earlier alloc body; V2 explicitly reconstructs the model-only HIGH196 view while preserving the full cutpoint guard. No product source changed for that correction.

`DEFERRED_LARGE_ARTIFACTS.json` identifies the large original full-source inverse, ABI, SSA and bounded-model proofs retained on the host. They are re-created by the source entry and are not represented as included in this small archive. The exact reference and shared-layout proof are included with bounded zlib decoding and complete hashes. Native size and native behavior remain unverified for this increment.
