# R54 tracked-copy entry repair and shared phase body

The actual native comparison exposed a protocol conflict at opcode 60018. The inherited `inherited-copy-grad-r0-d0` control requires status 7 and an unchanged Owner; the old implementation returned status 0. The full original 731-case task remains failed. Complete saved case records contain 731 ordered cases and 2,193 calls, but those successful case records do not override the failed refusal control. The additional 1,068-case native population has not run in that attempt.

## Implementation

`r54_copy_entry_repair_v1` adds an explicit check at `rankn_to_copy_command`: version 1 accepts an untracked source, and version 2 accepts a tracked source. The two current public clients select the version from the already-read `requires_grad` metadata. Unsupported versions and invalid existing fields retain their refusal behavior. The shared differentiable copy implementation remains unchanged.

The repair changes one HIA function and five members of the complete 110-member source/client input. The original 64-unit checks and all fourteen source/build limits pass. The local command-trace check covers 8,704 comparisons, 5,916 public-to trace comparisons, 117 version refusals, 20 original protocol refusals, 54 read-trap prefixes, and eight complete-function mutants. These are source/control checks; native numerical acceptance is still pending.

`r54_copy_phase64_reuse_v1` builds on that exact repaired source. It verifies that the complete 3,893-byte `hardswish_inplace_phase64_r46_v1` body equals `native_parameterized_leaky_phase` after replacing only the function name. The former now calls the same existing implementation through its exact signature. The aggregate source, one unit and its manifest change. The complete 110-member before/after identities, reversible edits, updated unit, complete compressed runtime, and preparation source are included.

## Combined candidate

| Property | Result |
| --- | --- |
| HIA functions | 4,470 |
| Source blocks | 44,359 |
| Source instructions | 211,317 |
| Compile units | 64 |
| Original limits | All 14 retained |
| Ordered exports, exported ABI and module dependency graph | Unchanged |
| Public client members relative to the copy repair | All 28 unchanged |
| Complete runtime | 15,711,275 bytes; SHA-256 `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755` |

The phase reuse removes 54 source instructions relative to the copy repair. No machine-image size, stack saving or numerical qualification is inferred from that count. The next checks are a fresh 64-compilation-plus-link build under the original 16 MiB image cap, complete machine/stack inspection, the unchanged 731/1,068 native comparisons, and actual public copy/autograd and hardswish regressions.

## Evidence

The original failed attempt includes all 42 control frames, three complete Owner snapshots, the 39 changed Owner words, and all six pages of the case log. Transport files explicitly marked `plusLF` retain an added local newline; `VERIFY_ACTUAL_FAILURE.py` removes that one framing byte before decoding and checking complete original stream/file identities. No failed check is relabelled as a pass.

These are isolated candidates and evidence packages. Full SOURCE admission, native numerical acceptance and the full PyTorch rewrite remain open. The separately running matching SOURCE v3 passed its previous Query obstruction and subsequently failed its Core child; that task's result does not qualify this candidate.
