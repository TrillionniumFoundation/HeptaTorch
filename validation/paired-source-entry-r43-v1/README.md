# Paired F64 source entry and native qualification, R43

The public entry is `tools/current_runtime/paired_f64_entry_r43_v1/build.py`. It reconstructs the complete 60-file HIA source/client snapshot, restores the exact public compiler and Image16 linker, and performs a fresh 42-compilation-plus-one-link build. It does not rebuild historical parents. The entry package has exactly 37 files; additional qualification files live in this separate directory so its exact-membership guard remains valid.

## Build the verified image

```sh
python3 -I -S -B tools/current_runtime/paired_f64_entry_r43_v1/build.py \
  --repository "$PWD" \
  --output "$PWD/build/paired-f64-r43" \
  --inputs-sha256 28c5483e1d17efdebd97694fbff95f7c53d177d38f25eec6c0a971a5591a12cc
```

Use a new output directory. `OUTPUT/ARTIFACTS.json` gives the image, isolated client and source paths. All 42 object files, the whole image, runtime, manifest and link request were reproduced byte for byte by the actual public entry. Its six complete reports are under `entry-reports/`.

The image is 15,073,280 bytes, SHA-256 `b5e1f0eded3db4fcc508caad20c828ec5d94275fb078d1fe01977f9bbb2393e1`; the runtime source is `dd0bd789310b9f7024eb33324f00d13a6e2e48440eac38ecda8f0922196cc7f5`. It has 3,969 functions in 42 units and 32,396 external calls, leaving 372 under the unchanged limit.

## Source changes

Seven complete function before/after pairs and three complete new HIA functions are published under `functions/`. They add the qualified paired-multiplication path and noncontiguous external-seed handling while preserving the seven-parameter partial-backward ABI, single-frame boundary, existing graph/Saved checks, the 934 prior function placements and all thirteen frozen ACK client modules. Four additional whole-owner moves are recorded in the handoff. The complete source proof and all-sixty-file inverse report are under `source/`.

The view-gradient path also releases the internal exclusive scratch publication after successful propagation. Previously a temporary gradient remained publicly marked after the view path, so the collector correctly retained it. The repair clears only that successful internal scratch ownership; real public gradients, retained aliases and failure rollback remain covered by actual lifetime and complete owner/wire checks.

## Same-image semantic results

The original layout16 and boundary24 passed on this exact image, with full 84-word descriptor/eight-table and owner/wire checks. Original positive20 and retained16 passed. The actual Torch20 comparison has zero field or stride mismatches. Its immutable historical status string still contains `LAYOUT_OPEN`; the final fields `forward_stride_parity_qualified`, `forward_layout_mismatches` and `failures` record the actual closed result.

The original192 and original2130 plus14 protocol controls passed. The original154 remains **142 PASS / 12 FAIL**: twelve original assertions require rejection of operations that the new code now supports. The original failures and all twelve matching execution prefixes remain published. Two complete derived16 programs give 32 passing cases against actual original Torch4 plus newly captured Torch8, retaining every other numerical and error predicate. The original122 cases outside those two programs remain unchanged. None of these facts relabels the original154 as passing.

The complete original JSON reports in `regression/` and the source handoff remain unchanged. They identify larger operator-side raw records that are not copied into this small Git qualification directory; this directory is not a standalone distribution of every raw frame.

## Remaining integration

The entry restores ACK13 only to its fresh output directory. The repository's live fourteen-module client, the complete full35 suite and promotion of either default build entry are still separate work. This snapshot also does not include the subsequent public `copy_` implementation. It does not claim complete PyTorch parity.
