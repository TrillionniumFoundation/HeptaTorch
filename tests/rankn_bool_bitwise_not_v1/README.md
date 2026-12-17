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

## Completed native and independent raw replay

Both complete gates have now passed on the exact common2778 source
`c29ae1b2d817800d2ee8c29bdff5ddc31b60af9ae04fdc9e7e81fcb51f9818fd`
and ELF `b6870d0f8ffbee311169fc28baae4c2be75c8d988245083464dadec5d8d34ec4`.

| Actual result | Complete observed count |
| --- | ---: |
| Original numerical inputs and successful calls | 311 |
| Compared original output elements | 3,766 |
| Native child sessions | 22 |
| Request/response frames | 1,986 |
| Complete Owner observations | 2,938 |
| Reconstructed logical Owner bytes | 2,053,732,512 |
| Actual allocation refusals followed by smaller numerical recoveries | 2 |

The native process completed in 501.9333258299157 seconds and the independent
pure process in 494.83495680009946 seconds. Both returned zero, reached both
stream EOFs, emitted no stderr, and left no running descendants. The pure
reader consumed all 1,285 unique Owner records and all 816 compressed blocks,
including every whole-block CRC, raw digest and numerical/control predicate.
All 402 physical source files and the complete eight-build admissions were
checked before and after. The two original reference calls per input remain
622 actual Torch calls; the independent pure stage launches neither Torch nor
a native tensor process.

[The complete result capture](evidence/native-and-pure-v2.json) retains all
original per-session summaries, both complete process receipts, the unchanged
original report identities and exact native/pure results. The original native
report is 7,986,544 bytes with SHA-256
`6804b3bc67ac9a8e223ffec16043020f709e3bcf4a6afa55522111323befc980`;
the original pure report is 8,075,453 bytes with SHA-256
`8d9268b3a7dde44f79b5d3c4dbaaa03ce05c0d91443a3a09025905f1bd0e8d2b`.
The whole raw records and both reports remain bound to their original paths
and are included in the separate complete cold-build/numerical checkpoint.

The first native attempt failed before creating a native session because its
wire import selected the Owner client instead of the protocol implementation.
Its complete original driver, process and streams remain in this package. The
second attempt corrected only that import and added the six-export interface
preflight. HIA code, original numerical assertions and resource budgets did not
change. The later report-capture launch with an unknown outcome is also retained;
its future execution was fenced, and the successful capture used a new output.

This finite Bool `bitwise_not` result leaves the complete PyTorch declaration,
derivative and subsystem qualification counters unchanged. Whole installed-wheel
custody is outside the original discovery reference's three-loaded-member scope.
