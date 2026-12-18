# Owned CPU F32 RMSprop: complete public source

This change introduces optimizer kind 4 through the existing public command
family 71–79. It provides creation, step, zeroing gradients, parameter-group
inventory, parameter publication, lazy state inventory/publication, adding a
parameter group, and normal optimizer release. Its numerical kernels are the
sixteen unchanged RMSprop math helpers in the exact 3487-function parent.

## Source and verification boundary

The parent is 11,334,645 bytes with SHA256
`46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe`.
The composed production source is 11,464,199 bytes with SHA256
`1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420`.
It contains 3532 functions: 43 new helpers and two exact aliases of the original
dispatch bodies, with only the two dispatch entry bodies routed through kind 4.
All other 3485 parent functions, including every math helper, are unchanged.
The source checker verifies complete derivation, typed calls and CFG edges,
function-wide SSA, native argument limits, and an exact whole-parent inverse.

Both complete production native builds passed the unchanged eight-file builder,
compiler/linker, stack gate, 16 MiB image budget, 64-object limit, and original
resource and process supervision. Each used 31 compilation units. All 100
non-report products, including the 12,943,360-byte executable, are identical.
The executable SHA256 is
`8b4f5f6923440b2e0bea4b0b789c24833454a1d1189ad8ece3c31ddacfc8206c`.
This source package does not itself claim public API numerical qualification;
that observation must bind this exact source, build pair and executable.
The separately completed 89-function mathematical fixture is not public API
qualification and is not substituted for this complete build.

## Exact option representation

Creation carries eight little-endian u64 words: binary64 lr, alpha, eps,
weight_decay and momentum, followed by centered, maximize and a reserved zero.
Group overrides select the first seven words with a mask no greater than 127.
Omitted options inherit the exact default words. The first five options accept
the same nonnegative ordered real scalar range used by PyTorch RMSprop;
negative zero is accepted. This finite CPU profile does not qualify infinities.
Centered and maximize are canonical zero/one flags.

The alpha complement is computed as binary64 `1 - alpha` and only then narrowed
to binary32. The original binary64 momentum and weight decay determine whether
their branches are enabled, including positive values that underflow to F32
zero. Maximize precedes coupled weight decay; epsilon is added after the square
root. There is no centered-variance clamp. The pinned mathematical source and
official PyTorch source evidence live in `../rmsprop_math_f32_v1/`.

## State and versions

The unchanged owned layout has a 96-byte header, 80-byte groups and 96-byte
parameter occurrences. The four stable state fields are:

| Field | Tensor | Presence |
|---|---|---|
| 1 | step | Every initialized parameter |
| 2 | square_avg | Every initialized parameter |
| 3 | grad_avg | centered |
| 4 | momentum_buffer | Original F64 momentum is positive |

Inventory has 80 bytes in every mode: parameter incarnation, mask, and four
generation/public-handle pairs. Mask zero denotes uninitialized state. Initialized
masks are 6, 14, 22 or 30; each optional slot is checked independently and absent
slots remain zero. The public step scalar uses the existing default F32 state
allocation. F64 default scalar-step selection is outside this public profile.

`grad=None` bypasses state initialization and every update. A defined zero or
empty gradient performs a step. Each present gradient increments parameter and
step versions once, square_avg twice, centered grad_avg once, and an enabled
momentum_buffer twice, matching the in-place operations in the pinned PyTorch
implementation. The input gradient is not modified by step.

## Reproduction

Run `emit.py --parent PARENT` to derive the exact overlay; then run
`compose.py --parent PARENT --output FRESH` under `python3 -I -S -B`.
`derive_build.py` reproduces the two production build controllers from their
complete mathematical-build bases and verifies their whole-file inverses.
`resource_build.py` takes the exact parent, frozen builder root, compiler,
linker, original supervisor, repository path and a fresh output directory.
`native-source-manifest.json` freezes every required build-source input.

The task's normal numerical observation uses public protocol responses and
stdin/stdout. It performs no process-memory inspection, machine-code analysis,
or lifecycle-error reproduction. Normal release does not claim coverage of
unrelated lifecycle domains. This addition does not claim a complete PyTorch
rewrite, GPU behavior, sparse gradients, capturable/differentiable execution,
foreach behavior, serialization/loading, or public F64 parameter support.
