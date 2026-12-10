# Integrated HIA candidate 1119

This directory composes the ABI-corrected 1102-function candidate with the frozen
F32 NanToNum implementation. The resulting program contains 1119 HIA functions.
This is a function count, not a count of implemented PyTorch APIs.

## Exact source identities

| Role | SHA-256 |
| --- | --- |
| Executing HIA source | a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17 |
| Projector | 133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0 |
| Source contract | 027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a |
| Corrected 1102 parent | a1da44ca7c645e50781f2424eb5bda6edd220d931bac95701ef69635f5d3b4fb |
| Independent NanToNum component | 7679d46f8e0cd6816ac9d13db76b6fa7e7f7a8f5e3f5ffe47e5fc9e1da02a7dc |
| Original 800 source recovered by the complete inverse | aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c |

The immediate parent is declared by integrated_activation1102_abi. Its single
function correction removes two redundant parameters from the PReLU coalescing
block and recomputes them by read-only descriptor access. The original generic
builder still enforces its 16-parameter limit. The original 1102 cold failure
and the original 18-parameter function remain in their separate evidence.

The NanToNum component is nan_to_num_f32_v4. All of its numerical and layout
helper bodies are preserved byte for byte. The component adds 17 functions and
changes six integration functions. Both previous dispatcher bodies preserve
the complete executing parent, including its PReLU implementation.

Four shared integration sites retain the earlier graph membership and add
graph 78: saved input selection, direct gradient edges, incoming gradient
layout dispatch, and contribution preservation. Incoming layout dispatch
keeps both PReLU parent edges and the previous F32 multiplication route.
The full source inverse recovers the exact corrected 1102 parent. The independent
NanToNum inverse and the entire original 800 ancestry are also checked.

## Source admission

The build driver runs the original aggregate parser and physical partitioner
before expensive source controls or compiler invocation. Neither limit table
is replaced. The 17-parameter negative control still has to fail.

The local source gate preserves all 215 corrected-parent mutations and all
62 NanToNum mutations, then adds eight composition mutations. Every one of the
285 complete damaged programs must be rejected by both production admission
paths. The original 111 ancestor controls execute once in the cold-build
driver, giving 396 mutation cases and 792 production refusals in that run.

The gate also interprets the actual composed HIA membership and dispatch
instructions for 2106 graph-membership assignments and 324 incoming routes.
It preserves the original membership interpreter and comparator by whole-file
inverse. The original 3084 refresh guards, 1548 metadata guards and complete
42-function SSA/call/block checks remain required.

The source/model preflight rebinds the original HIA interpreters to this
complete source. It preserves each original comparison function and checks
the complete inverse of the binding edits. PReLU and NanToNum model results
are recorded independently of native qualification.

## Runtime qualification

Two cold builds must use different physical output files and freshly execute
every compiler and linker process. All source, object and executable bytes
must agree. The complete original physical build reader is unchanged.

PReLU, NanToNum, Mish and mixed-operation qualification use separate frozen
qualification envelopes and the same final cold pair. A component's earlier
native PASS is not transferred to this candidate. Each numerical report and
its complete physical readback have their own identities and terminal records.

This directory does not replace the default 800-function entry. It does not
close the full PyTorch rewrite scope, provide a general PyTorch compatibility
claim, or claim unmeasured dtypes, devices or higher-order differentiation.
