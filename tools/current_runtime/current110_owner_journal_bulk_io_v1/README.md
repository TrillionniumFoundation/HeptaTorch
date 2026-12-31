# Owner journal: bulk reply and scratch transfer

## Implemented HIA change

The candidate replaces the continuous IO portion of `owner_inspect_journal_transfer` with two bounded `buffer.copy_range` operations for each save or restore: 64 reply bytes and 5,056 scratch bytes. It uses explicit read loans and ends each loan after its copy. The nine-word header loop, descriptor loop, admission guards and every other complete function are retained. Each journal transfer removes exactly 640 calls to `heptatorch.getw` and 640 calls to `heptatorch.putw`.

[The complete HIA candidate](candidate/owners.hepta) is 47,552 bytes / `fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb`; its v9 input is 52,179 bytes / `91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c`. `OWNER_IO_COMPLETE_INVERSE.json` preserves the entire old and new source segment and whole-file pins.

## Actual source models and cut cases

Root executed the unchanged original population with the narrowly adapted complete checker. All 52 original entry/cut cases preserve every original result, Owner, reply and scratch field. The original 48 complete wrapper cases, four adversarial scratch cuts, seven admitted header boundaries, 96 truncated prefixes and both omitted-domain mutants remain present. The maximum 65,535-descriptor-word / 256-page / 529,472-byte journal restores all three buffers exactly.

All original call traces and every other executed complete body are compared. Only the expected word IO calls disappear; all other call ordering is equal. Maximum interpreted steps decrease from 2,120,896 to 2,097,934. The actual checker took 25.435 seconds under the original 90 CPU-second / 120 wall-second / 2 GiB limits, with exit 0 and empty stderr. The complete original 3,354,295-byte proof and new 1,633,975-byte proof are preserved, together with the full comparison and process record.

The checker changes are fully inverted: the exact Owner source pin, an existing copy primitive strengthened to reject negative offsets and record full read/write spans, and relocation of the same two original omitted-domain mutants to the new copy lengths. No original cases or refusal predicates are removed.

## Actual native build

The diagnostic recompiles the new Owner module and links all 64 objects, reusing the other 63 exact original objects. The new Owner object is 57,656 bytes / `231a8d87731b513a6591626cfb2e908dfd104e4a2262eb7035ca42c27a67f277`. The complete linked image is 16,773,120 bytes / `7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc`, 4,096 bytes below the original 16 MiB image cap and 4,096 bytes smaller than v9.

Compilation and linking actually completed in 0.093 and 25.227 seconds, with exit 0 and empty stderr. All 64 object inspections are retained; the diagnostic reports a 467,920-byte longest stack path. This reused-object diagnostic does not stand in for the full fresh 65-process build or formal machine gate.

The complete build custody includes all eleven original members, 55,858,847 bytes, including compiler/linker binaries, both complete inputs and streams, final image and the model proof. Fourteen bounded parts preserve the nine unique byte objects and all duplicate/empty-member aliases. Root independently decoded every part from immutable Git, checked the whole container, all original SHA-256 and Git object hashes, and then actually restored every byte after executor replacement. See `ROOT_GIT_CUSTODY_REVIEW.json`, `RESTORE_BUILD.py` and `RESTORATION_REPORT.json`.

## Native comparison and formal status

The first local full copy112 / two-round comparison started, but its completion was not retrieved before executor replacement. Its exact state is retained in `WIRE_EXECUTION_STATE.json`; it is not counted as a pass. The separately identified recovered comparison has now actually passed all original112 inputs, two rounds and both images:448 native processes and215,640 frames, all complete outputs equal to their original captures, exit0 and empty stderr. It finished in233.4155 outer seconds (233.0898 worker seconds) under the original330/420-second and4 GiB/Nice19 bounds. The entire1,464-file /57,434,106-byte actual input/output record is preserved losslessly; root independently decoded every immutable Git byte and all SHA-256/Git hashes. See `WIRE_RECOVERED_PROCESS.json`, `wire-recovered-actual-v1/` and `wire-custody-recovered-v1/`. The original interrupted attempt remains outcome-unknown.

The distinct v9 formal [run 52906211096](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52906211096), at `cb1fbf9d133d26a8be25eed025079cf3f4a76a60`, has completed with failure in both original3043 steps. All first ten stages, including complete source110, fresh65, machine64 and original bridge controls, passed. Complete report readback and artifact preservation also passed. The full original failure artifact is being audited separately; this v10 candidate has not acquired either original3043 qualification.

Canonical current110, the global default, all original resource bounds and all seventeen complete-contract gates remain unchanged. Complete SOURCE and original32 remain open.

## Contents

- `owners.before.hepta`, `owners.after.hepta` and `candidate/`: complete actual source and exact build inputs.
- `CHECK_QUERY_JOURNAL_BULK_IO.py`, `RUN_MODEL.py`, whole inverses and `ROOT_MODEL_REPORT.json`: original finite source-model evidence.
- `native-build/REPORT.json` and `build-custody/`: full diagnostic build and lossless original bytes.
- `BENCHMARK_WIRE.py` and its complete inverse: all original copy112 inputs and comparator preserved.
- `ROOT_REVIEW.json` and `DELIVERY_LEDGER.json`: exact published source and observed scope.

## Observed wire replay cost

The baseline used113.480162 summed process CPU seconds and117.878783400 summed wall seconds; the bulk-IO candidate used109.350541 CPU seconds and113.144272778 wall seconds. All per-case/two-round values remain in `WIRE_COST_ANALYSIS.json`. 22 cases exceed a1.10 CPU ratio in both rounds. These sequential observations do not establish a causal speedup or exclude local regressions. All wait4 RSS records share a57,744 KiB accounting floor and are not interpreted as independently measured native peak memory. Original3043 and complete application qualification remain required.
