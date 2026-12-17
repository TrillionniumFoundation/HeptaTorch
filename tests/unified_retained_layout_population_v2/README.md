# Complete 240-layout execution with the captured warning

The exact common2699 HIA image passes the full new 240-case retained-leaf
population and its complete independent physical replay. The result is recorded
in [result-v1.json](result-v1.json). All actual outputs and gradient states were
compared against the original fresh pinned Torch collection.

| Actual population | Count |
| --- | ---: |
| Cases and native sessions | 240 |
| Logical-not calls | 1,200 |
| Retention operations | 960 |
| Backwards | 480 |
| Gradient getters | 960 |
| Complete-prefix rollback controls | 1,920 |
| Original F32 AD-domain refusals | 1,200 |
| Malformed-retained refusals | 240 |
| Stale-capability refusals | 1,920 |
| Native frames independently replayed | 14,640 |
| Complete Owner observations replayed | 27,360 |
| Cumulative logical Owner bytes read | 19,125,296,640 |

The population covers ranks 5–64, two active axes containing six elements,
dense permutations and layouts with holes, noncanonical singleton strides,
nonzero storage offsets, and both retained views and direct-leaf clones. The
native scope remains bounded F32 CPU autograd with the inherited 256-element
leaf limit. Overlapping leaves, arbitrary layout combinations, higher-order AD
and F64 autograd are separate open contracts.

## Exact warning admission

The original v1 Torch child exited zero after all 240 cases. The original
supervisor exited one because its empty-stderr predicate encountered a real
PyTorch gradient-layout performance warning. The complete 554-byte stderr has
SHA-256 `f0961fb7e304c821fce1edca2669341c0ef7af08007e6478883ab3d289002fab`.
The warning describes the first actual `rank05-dense-view` leaf and both recorded
backwards, with shape `[1, 3, 1, 2, 1]` and strides `[7, 1, 13, 3, 0]`.

This separate profile changes exactly the original reader's required stderr
length from zero to that captured length, then requires equality of every
stderr byte, its complete digest and size, the actual parameter and gradient
geometries, and three complete installed Torch source files. It also hashes the
entire original failed outer process receipt and requires that receipt to remain
`FAIL_STAGE_ATTEMPT_PRESERVED` with exit code one. Unexpected warnings, an added
newline or a changed byte are rejected. Two actual negative controls verified
those rejections. The original Torch observations, warning, process receipts,
v1 source files and numerical predicates are unchanged.

The complete installed `grad_layout_contract.h` explains the observation:
its layout predicate rejects a zero-stride singleton gradient, while the dense
clone path preserves the variable's strides. The retained installed
`accumulate_grad.h` and `autograd/graph.py` bind the warning and backward call
sites. Native emission of an identical performance warning is not qualified.
No warnings were filtered, discarded or replaced, and Torch was not rerun by
this admission or either native/pure gate.

## Source, process and evidence binding

The four v2 entry/configuration files and all 162 original population, engine,
build and decoder sources are captured and rechecked before and after actual
execution. The complete native and pure driver inverses change no original
case, gradient, rollback, lifetime or Owner predicate. The whole 52-unit build,
all 53 compiler/linker processes and 60 portable inputs are read, including the
complete common2678 and common2671 source/build ancestry.

The exact source SHA-256 is
`0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503`;
the actual native ELF SHA-256 is
`021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5`.
Native execution completed in 182.599 seconds and full replay in 81.318 seconds,
both with exit zero, empty stderr, complete EOF and no resource violation.
Physical replay consumed every request, response, Owner object and compressed
block and read 1,845,423,360 read-only and 3,690,846,720 rollback bytes. It starts
no native or Torch child process. The numerical checker is shared with native
execution; this is an independent physical decoder, not a second independent
numerical oracle.

Use `run.py` and `replay.py` with their documented `--help` arguments and fresh
output directories. They require the exact original reference and three
complete build trees. The historical absolute paths in the original capture
remain part of this local profile; relocation requires an explicit successor
admission and cannot be obtained by rewriting the old receipts. The first
reference supervisor failure remains unqualified, and this finite result does
not change the complete PyTorch acceptance denominator.
