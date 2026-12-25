# Weighted NLL: reuse the existing dimensions helper

This isolated source increment replaces nine repeated dimension sequences in `classweight3471_cascade` with calls to the existing same-owner `capacity_f32_nll_dimensions_r46_v1`. It adds no helper, import, export, public API or signature slot. The complete owner19 unit remains at 111 definitions and 223 signatures.

## Recorded object measurement

| Quantity | Original owner19 | Modified owner19 | Change |
| --- | ---: | ---: | ---: |
| Executable text bytes | 462,784 | 458,039 | -4,745 |
| ELF object bytes | 569,848 | 564,888 | -4,960 |
| External relocations | 787 | 778 | -9 |

These values come from two recorded executions of the same pinned compiler with complete original and modified owner19 inputs. The baseline object is byte-for-byte identical to the prior AvgPool experiment's baseline. These are standalone object measurements. No complete linked-image reduction, runtime behavior qualification, or change to the running 4402 source chain is asserted.

## Scope and preserved operations

The cascade is reached through the existing ordinary F32 route: `classweight3471_nll` checks `valid_f32`, takes its rank-at-most-two branch, and calls the original admitted constructor, which reaches `classweight3471_forward_reduced` and then the cascade. The cascade is not described as having its own input guard. Complete original callers, Long-target and weight contracts, and guard bodies are included.

Eight substitutions use mode 0; the loss block uses mode 1. Each retains the five ordered observations: descriptor pointer, rank, offset 96, another independent offset 96 read, and offset 104. No memory or rank constancy is assumed. The full 22-block proof preserves all 76 opaque events, checked operations, floating-point operations, errors, Saved interactions, branch conditions, edge arguments and returns. Thirteen other blocks are identical. Original instructions fall from 228 to 102.

## Local replay

Run from the repository with a new output directory outside this package:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_weighted_nll_dimensions_static_r46_v1/replay_local_static.py --output /tmp/weighted-nll-dimensions-replay
```

The runner checks every locked UTF-8 member and Git blob hash; replays the exact transform, all-u64 effect and caller-scope proofs; reverses the complete owner19 unit; checks the seven controller, seventeen request and three launch changes; and parses the two compressed recorded ELF objects. It reads the original failure and FIFO repair evidence. It does not invoke a compiler, linker, source-admission gate, native runtime or Torch. Object data is never executed.

The earlier full 82-source/14-client inverses and frozen parent plans are referenced by their original size and SHA-256 in `evidence/PROVENANCE.json`; the local command does not restore that deep parent chain. Explicit aliases replace private operator paths and job identities only. Full original records and projection inverses remain in the private publication receipt. Raw HIA, transforms, typed verifiers and recorded ELF bytes are unchanged.
