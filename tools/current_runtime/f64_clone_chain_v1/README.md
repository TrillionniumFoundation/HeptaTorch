# F64 clone-only chains on the strict2725 runtime

This isolated HIA successor addresses an observed second-clone refusal. The fixed strict2725 runtime succeeds at the first F64 clone, then returns status 7 for a second clone through both opcode 18 and the memory-format clone entry. The preserved counterexample contains two complete sessions, four actual refusals, 22 frames and 56 Owner observations; its complete raw replay also passed.

The source adds clone-only graph traversal and identity backward for dtype 4, ranks 0–4 and the inherited maximum of 256 terminal-leaf elements. It accepts multiple successive clones of an admitted direct leaf. Other parent operations and views retain their prior admission behavior. No new wire opcode, descriptor field or host numerical computation is introduced.

## Native design

Five complete existing bodies are replaced: `clone`, `native_memory_format_clone`, `command_argument`, `f64clone_copy_valid`, and `f64clone_root_backward`. Each original body remains as a declaration-only alias. Three new helpers validate each complete clone descriptor and walk strictly decreasing parent indices to the original direct-leaf validator. The selected F64/opcode-18 CFG is preserved, with only the selected predicate symbol changed.

A one-edge clone delegates its complete prior backward implementation. A longer chain creates the original leaf contribution with the unchanged F64 gradient-copy helper, accumulates independent retained gradients at each requested nonleaf node, and accumulates the terminal leaf. The original seed, value-copy, arithmetic, Version, graph reference and release helpers remain byte-identical.

A small fixed-Torch semantic probe has actually observed 12 scalar/vector cases at depths two and three, with no/root/all retained gradients and 36 backward calls. The observed leaf versions are 1, 2, then 1 after clearing; retained nonleaf gradients begin at version 0. That semantic probe is separately labelled and does not claim the full installed-wheel custody or native successor qualification.

## Complete source proof

The exact parent is 8,974,063 bytes, SHA256 `e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538`. The current source is 9,002,237 bytes, SHA256 `116b521a347bafadfec06b800b54023117ded0d8373d8aba1b4107321f762e32`, with 2,733 complete functions. The composer regenerates all 13 authored bodies, restores every parent byte, locks the complete 336-function dependency closure, checks all call ABIs and the complete internal DAG, preserves the exact nine linked external names and original u64 dispatcher partition, and checks old and new read-only closures.

The first whole-source checker rejected the unchanged linked external names because it mistakenly required every linked function to be an HIA body. Its complete source and process failure are preserved separately. The corrected checker compares the exact parent external set and traverses every internal edge; it does not change any HIA byte. Four actual source corruptions are rejected.

```sh
python3 -I -S -B tools/current_runtime/f64_clone_chain_v1/compose.py \
  --parent /absolute/path/to/strict2725/aggregate.hepta \
  --output /fresh/source-directory

python3 -I -S -B tools/current_runtime/f64_clone_chain_v1/build.py \
  --parent /absolute/path/to/strict2725/aggregate.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker-image16 /absolute/path/to/stack-module-linker \
  --output /fresh/native-build-directory
```

An isolated checkout can pass `--repository /absolute/path/to/the/fixed/repository`. The build driver preserves the complete original image16 driver by a reversible derivation, including every fresh-object, compiler/linker, source partition and process predicate.

At this source publication, the new 2,733-function runtime has **not yet been cold-compiled or numerically qualified**. The old runtime counterexample and actual Torch observations are evidence for the missing behavior, not a native pass for this successor. Full PyTorch compatibility is not claimed.
