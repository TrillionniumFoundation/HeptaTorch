# Explicit F32 public autograd version 2 on the complete 2384 image

This source candidate reconstructs the complete binary/triangular-AD 2384 parent and adds an explicit version-2 interface at opcodes 217 and 221. The new image has 2388 functions: two gateway functions, one response emitter derived from the entire original 60011 emitter, and one alias containing the entire previous command body. Only the outer command body changes. Every other parent function remains byte-identical.

The new public entries call the existing generic F32 backward and gradient-ownership implementation. Consequently, a supported F32 graph can be reached through generic opcode 57, opcode 217 version 2, or opcode 221 version 2 without creating a separate gradient namespace. Actual same-leaf and same-graph numerical qualification remains a separate required gate. This package does not implement Half/BFloat16 VJP traversal of 60011 graphs.

## Explicit interface

The request remains eight unsigned 64-bit words:

`[opcode, 2, action, target, argument0, argument1, 0, 0]`

The receiving target must be a current public F32 tensor of rank 2 through 4. The outer selector first checks the opcode and version; every version-1 command goes directly to the entire previous dispatcher. A version-2 command outside the declared F32 target domain also reaches that unchanged dispatcher and retains its existing refusal behavior. The entire selector closure is checked for absence of state writes and error setters.

| Opcode | Action | Behavior | Arguments |
| --- | --- | --- | --- |
| 217 or 221 | 1 | Existing generic F32 backward | Explicit public seed handle; retain-graph flag 0 or 1 |
| 217 or 221 | 2 | Publish the existing bound gradient | Both zero |
| 217 or 221 | 3 | Clear the existing gradient binding | Both zero |
| 221 | 4 or 8 | Existing rank-N metadata query | Both zero |
| 221 | 5 or 9 | Existing logical-order raw F32 value read | Both zero |
| 221 | 6 or 10 | Existing public tensor release | Both zero |
| 221 | 7 | Existing differentiable F32 as-strided constructor | Wire-geometry offset; exact length 80 |

Action 7 uses the original ten-word low-rank geometry representation: rank, four shape words, four stride words, and absolute element offset. The new wrapper checks the complete wire range and destination rank 2 through 4 before calling the existing constructor. All original shape, offset, layout, allocation, graph-recording, public publication, retained-base and rollback checks remain in that constructor. This keeps every object returned by the new view action within the new public interface domain.

Backward uses the original `backward_command`. Gradient retrieval uses the original `gradient_get_public`, including its existing publication and handle rules. Clear uses `gradient_assign(..., 0)`. Release uses `drop_tensor`. Successful mutating commands use the original `finish_command`; view creation uses the original `shape_command_finish`. The gateway contains no new numerical kernel, copied gradient buffer, host numerical execution or alternate gradient registry.

Metadata retains the complete original `rankn_adview_common_write_query` format, with a 112-byte fixed prefix and 16 bytes per dimension. Value reads retain the original `rankn_read_values` implementation and return four bytes per logical F32 element. Existing response status and zero-on-error behavior come from the complete 60011 emitter, with only its function declaration, block arguments and opcode expression explicitly derived.

## Complete source and build binding

`compose.py` verifies the actual 2384 source admission, reconstructs all source bytes through the original constructor and compares the entire regenerated admission. That constructor independently reconstructs the 2375 and 2380 siblings and their common 2371 parent. The accepted parent is not identified solely by a function count or an executable hash.

The full original command is retained as `f32_public_ad_v2_previous_command`. Removing all four additions and restoring that complete body recovers every parent byte in original order. The composer preserves the complete old 217/218/220/221 commands, generic gradient functions, graph walkers, retained-view/lifetime policies and all original 60011 functions. It checks the emitted full-source SSA, function ABI, call graph, interacting closures and absence of session-family selection.

The static preflight runs all original parent source controls plus twelve corruption controls for the new authoring files. The cold builder is derived by nine explicit edits to the complete 27035-byte original builder. The binding adapter is derived by eighteen explicit edits to the complete 18023-byte original binding reader. Both full originals are recovered byte-for-byte by the inverse transformations. No original process, stream, inode, source, native-artifact or two-cold-build predicate is removed.

The dedicated workflow executes every inherited source preflight, the new preflight, the pinned compiler/linker bootstrap, complete source reconstruction, two independent cold builds, full source/artifact binding and complete archive/native-member readback. Its complete 2384 workflow is recoverable through twenty explicit source edits, independently reviewed before publication. Source preflight files live in `tests/f32_public_autograd_v2`; numerical interoperability work belongs in a separate directory so that the fixed five-entry source census remains meaningful.

## Qualification boundary

This package is a source and cold-construction candidate. A successful workflow proves source construction and complete cold-artifact custody; it does not execute tensor operations or actual Torch references.

The required numerical gate must exercise the same leaf and the same operation graph across 57, 217v2 and 221v2, with triangular nodes and retained views, repeated accumulation, cross-entry clear/rebind, public-gradient identity and release in both orders, exact Owner bytes, shared Version records, private-leaf/private-chain retention, late transactional rollback and complete physical replay. Saved-gradient corruption must be rejected by the unchanged numerical reader.

Every original version-1 numeric and refusal population remains required on this image. The explicit current-domain IEEE221148 successor must retain its original refusal history; the old nonfinite refusal assertion is not silently relabeled. The original complete AD906, forward4944, binary/unary, training and full parent regression populations also remain required. Original resource limits are unchanged, including the unresolved 20 MiB recovery predicate on the unpatched 2384 parent.

Source-level preservation does not transfer any old executable's PASS result. True Half/BFloat16 typed-engine traversal of 60011, Int32 autograd, numerical correctness of the new same-graph interface and a full PyTorch rewrite are not qualified by this source package.
