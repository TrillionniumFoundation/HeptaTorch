# Complete Bool bitwise_not regression for common2778

This gate compares native unary opcode `157 / version 1 / action 4` with all
311 actual Bool input observations collected from the fixed Torch 2.15.0 CPU
build. The new HIA implementation is in
`tools/current_runtime/rankn_bool_bitwise_not_v1`.

The original reference producer actually made 622 calls: one `bitwise_not` and
one `logical_not` for every input. The two complete outputs agree on bytes,
dtype, shape, stride, offset and Version for all 3,766 elements. The retained
inputs cover all 256 raw Bool scalar bytes, vector tails through length 257,
empty values, transposes, gaps, overlapping and broadcast strides, singleton
axes and rank 64. The reference records bind three loaded Torch members before
and after execution. Their scope does not include a complete installed-wheel
inventory. The native gate reads these original observations; it does not run
Torch or calculate expected outputs in HIA or Python.

## Original observations and failures

The exact original discovery archive has 98,098 bytes and SHA-256
`06d391e6e2e0d43358189a4ce6f2cba2b85bba677225c9003d7c40de5aedb74a`.
Its entire original 89-file manifest is `discovery-members.json`. Both saved
objects were independently restored from Library to the remote test host.
Every file byte, mode, unique path and gzip CRC/EOF was checked, accounting for
593,716 original bytes. The archive includes all reference observations, input
recipes, producers, process/resource records and the old refusal capture.

Six public Bool `bitwise_not` calls actually failed with status 7 on the old2704
ELF. All 19 original frames and 24 whole Owner observations are retained.
The old image has SHA-256
`7c0b6d9a830e59e873661ebaf7726f0d81c827c827a76f89c512e22796d40125`;
the new common2778 image is a different artifact.

## Whole original assertions

`cases.py` selects every non-gradient Bool recipe from the complete original
731-case logical-not producer. It changes only the action from 1 to 4 and
restores all original rows exactly. `derive.py` specializes the entire original
minimum/maximum native assertion file at three explicit sites: the unary wire
command, response opcode and stale-input action. The whole original file is
recovered by the inverse transformation. All numerical, geometry, complete
Owner, independent Tensor/Storage/Version and lifetime predicates remain.

`reference.py` checks the complete immutable reference file inventory, all six
original fixture/snapshot producers, every full recipe and every original
observation. It maps the actual `bitwise_not` snapshot into the original native
assertion interface without changing its values.

The new unary controls cover version and action boundaries, all four reserved
words, invalid handles and request references, unchanged Bool rejection by the
old I64-only actions, unsupported floating and differentiable inputs, successful
request-local creation, and whole-transaction rollback after output allocation,
source/output release and a preceding F32 write. Real allocation failures use
the original 24 MiB address-space limit with large broadcast input geometry;
each refusal is followed by a smaller complete numerical recovery.

`replay.py` uses the unchanged independent raw-wire and Owner reader. It
reexecutes the same complete numerical and control assertions, consumes every
frame and Owner endpoint, and checks every CAS object, gzip CRC and raw digest.
It cannot start a native or Torch process. Resource replay reads the complete
captured child limits and retains the same allocator and recovery assertions.

## Actual final-image binding

The shared `tests/common2778_native_v1/binding.py` binds all 53 final compilation
units, 54 compiler/linker processes and 61 portable inputs. It also executes the
complete original seven-build admission against the real predecessor files.
The real complete eight-build readback passed before numerical execution.
Both physical source roots are retained. An explicit absolute-path-to-capture
map preserves every source byte and mode without rewriting original report
paths or compiler arguments.

Both `run.py` and `replay.py` require the shared thirteen build arguments plus
`--reference` and a fresh `--output`. `replay.py` additionally requires
`--native`. Use `--help` for the full interface. `resource.py` wraps either
complete gate with 900 MB/2 GiB startup reserves, 512 MiB/1 GiB running reserves,
a 256 MiB output ceiling and a 900-second deadline. Existing cold and numerical
profiles remain unchanged.

This source publication records the completed discovery, complete build
admission and source/reference preflight. Final native and pure results are
recorded separately after their actual executions. Complete PyTorch declaration,
derivative and subsystem qualification remains a broader integration task.
