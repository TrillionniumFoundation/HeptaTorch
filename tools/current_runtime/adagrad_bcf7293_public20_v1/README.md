# Adagrad F32: the fixed 20 cases and all 180 stages passed on bcf7293

This is a new public API execution against the exact unified `bcf7293` HIA
source and `5dc99a47` native image. The original fixed Torch observations were
read in full. Torch, compilation, and the HIA source VM were not rerun by this
application task.

## Observed result

The sole application execution, local session `29461`, completed all 20 cases
and all 180 stages. All 13,482 complete request/response frames, 180 successful
public opcode 53 checks, normal session closes, dual EOFs, process termination,
and input readbacks passed. The original numerical and state comparator found
no differences from the fixed Torch reference.

The outer supervisor measured 22.622479 seconds of total child CPU and
23.439621844998328 seconds elapsed, with exit code 0 and complete cleanup. The
original limits remain 90 seconds CPU, 120 seconds worker wall time, 150 seconds
outer wall time, 2 GiB address space, and nice 19. The original supervisor v3 is
byte-identical. No aggregate cgroup or universal Owner qualification is claimed.

| Role | Bytes | SHA256 |
| --- | ---: | --- |
| Complete HIA runtime | 16,091,283 | `bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b` |
| Complete source PROFILE | 29,401 | `9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d` |
| Executed native image | 16,650,240 | `5dc99a474065ced265ad861fff6f8201c23cce618569a467e86e1e0d809fafa9` |
| Original fixed Torch20 report | 1,454,466 | `4ad4d27e520bfc59ca55dac60c6b67a0dbaaefe51723cd65bd9bc9bb3d50b8dc` |
| New application REPORT | 3,048,598 | `4293a4d556cfcad708680281dc506ec2d7ded24b44b431938be19733de73efc6` |
| New application TERMINAL | 13,009 | `44c7857617299efc5325f93bd98d922e5f755d78a27c5a042ab70d42c2975d2a` |

The fixed cases cover F32 ranks 0, 1, 2, 4, 5, 17, and 64, the original ordinary
layouts, grouped parameters, undefined gradients, a vector of length 33, and a
broadcast gradient. Every case retains its original nine stages: initial eager
state, undefined-gradient step, first step, second step with closure, checkpoint
restore, zero-gradient tensors, zero-gradient step, zero-grad-none followed by
step, and rebinding a real gradient before another step. All parameter,
gradient, accumulator, step, group, state dictionary, storage, alias, and version
fields remain subject to the original comparator. Numerical updates execute in
HIA.

## Exact inputs and control changes

The complete 14-file client is copied from root's `0b78` composed client.
Thirteen files are byte-identical to the original Adagrad reference client.
The complete Adagrad class, all non-class module statements, and the other
unchanged public definitions are preserved. The only existing class differences
are the independently developed Adam and AdamW changes.

The new worker changes only the exact source, PROFILE, and client manifest
bindings and adds an actual MACHINE64 prerequisite. Every original observation,
arithmetic, scenario, trace audit, and cleanup function remains byte-identical.
The complete old/new controller text and all nine original-control substitutions
are included in `originals/control-derivation-v1/COMPLETE_CONTROL_INVERSES.json`.
The scenario and supervisor sources are unchanged.

All four public Adagrad HIA bodies are byte-identical to root's alpha-repaired
`0b78` source. The full named-call closure contains 812 bodies. Two reachable
shared old bodies and eight added low-precision helper bodies differ; the exact
complete bodies and all closure identities are recorded, rather than treating
the entire runtime as unchanged or transferring old application results.

The application binding whole-read all 113 package files, all 64 fresh objects,
all 65 original build process records, the entire link request, and the exact
image. It then read the completed MACHINE64 report, terminal, source index,
startup proof, and all 4,171,762 decoded proof bytes. These bind 64 objects,
27,227 imported call occurrences, and 470,272 required stack bytes to this same
source and image. These are existing completed observations; the admission did
not reexecute compilation or MACHINE64.

## Preserved failure and complete custody

The first new machine-admission reader rejected a Python tuple versus JSON list
comparison of the same physical input record. Its original code, report, and
terminal remain intact. The v2 reader uses exact canonical JSON comparison,
preserving every integer, byte identity, and physical identity field. Its full
one-edit inverse is included. Both that failure and the later successful
admission occurred before the sole application execution.

The complete archive contains 421 original files plus its inner census: 422 ZIP
members and 18,730,213 original decoded bytes. It includes all 326 application
files, every raw request/response stream, all 180 stage records, 20 case results,
all preparation and failure records, fixed client and reference bytes, and the
native/MACHINE evidence used for admission. The capture read every file again
and checked every ZIP member's full CRC, SHA256, Git content identity, and EOF.

The 2,179,194-byte ZIP has SHA256
`c3d1ab08b09ffa17a4515e8882e813d640c2b7938985fea0bf4e1a9ddbb325b4`.
Its 12 complete base64 transport records, exact raw INDEX, and exact raw CENSUS
are in `capsule/`. Original nanosecond physical metadata remains solely in
those exact raw records; the installation ledger does not copy it through
JavaScript numbers.

`RESTORE_COMPLETE_ORIGINALS.py --capsule <capsule-directory> --output <new-directory>`
restores and verifies every archived byte. A restored path has a new physical
identity. Restoration alone runs no tensor code and does not replay the bound
application request. All prior source/native failures, including the older
Adagrad compiler rejection, remain separate historical identities.

This delivery closes this fixed public F32 Adagrad cohort on this exact image.
It does not change the default installer, the acceptance registry, or global
PyTorch/Owner/source qualification counts.
