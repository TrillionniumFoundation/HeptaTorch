# Independent current-client low-precision SGD protocol review

## Result and exact candidate

**PASS for the Python source and explicit synthetic protocol cohort.** The unmodified candidate optimizer is 42,118 bytes, SHA256 `e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43`, Git blob `5c1814e020e7eae673124a41a34cd946fee1847f`. The parent is 41,570 bytes, SHA256 `0dca595e1fb925080ebbb40b4fb1bc2b97ec8def4c24bcc5a09f9fbd55138812`, blob `a485bf42867b7cde7f00ca1f07d7c096bb75e41b`.

The independent reader completely fetched all 14 candidate source blobs and the parent optimizer through Git, compared them with the local candidate, and saved their complete bodies in `COMPLETE_GIT_REFERENCE_BODIES.json`. The actual checker read all 14 candidate and 14 parent files, verified each byte count/SHA256/Git identity, replayed all nine edits forward and backward, and checked the entire Adam and AdamW bodies unchanged. The 13 other client files are byte-identical. The three modified SGD methods are exactly `_validate_parameters`, `_stateful_step`, and `step`.

## Actual execution

The immutable checker `CHECK_CLIENT_PROTOCOL.v1.py` (Git `289a21e451394204a4052fa6bd9e51a8ed42ee69`) ran once in new local Python session **35462**, exit **0**. It completed **159 fixtures, 3,078 complete synthetic request/response frames, 267 synthetic SGD requests, and 1,864 assertions**. Observed CPU was **1.924909751 seconds** and wall time **1.9896508480014745 seconds**, under this independent review's own 20 CPU / 30 wall / 512 MiB address-space bounds. These are not HIA admission limits and do not confer aggregate resource qualification.

The fixed actual report is `actual-v1/REPORT.json`, 98,357 bytes, SHA256 `f8ee270b3a0df185471add7126e690914e6713c76bc78faad90d274e77d9392b`, Git `4d81ccd3054019165065f89b7ff14f2847aba53f`. All 32 input files, totaling 1,536,935 bytes, were fully re-read after the fixtures; source identity includes device, inode, mode, size, mtime and ctime, excluding read-modified atime.

No HIA, source VM, Torch, subprocess, fork, or network operation ran. An audit hook was installed to reject attempts to create these execution paths; no such attempt was observed. The original native48 regression was not repeated.

## Cohort and findings

| Cohort | Fixtures | Checked behavior |
| --- | ---: | --- |
| Every permutation of four floating dtypes | 24 | Each parameter selects v4 for Float/Double or v5 for Half/BFloat16, in parameter order; all six scalar options retain exact binary64/flag encoding |
| Plain rank 0, 1, 4, 5 and 64 | 20 | Half/BFloat16 use v5 at every tested rank; original low-rank Float/Double commands are unchanged; high-rank Float/Double use v4 |
| Empty and noncontiguous synthetic metadata | 16 | Original metadata parser, dtype, shape and wrapper routing remain consistent |
| Absent gradients in mixed groups | 4 | Absent parameter is skipped, produces no state, and does not reorder active parameters |
| Three semantic errors by four dtypes | 12 | 611302/611304 overlap text, and 611303 dtype-specific overflow text |
| Wrong reply versions | 12 | Zero, opposite v4/v5 and uint64 maximum versions are rejected without retry |
| Ordinary atomic status 7 and 9 | 8 | Original parser-created NativeError object and status propagate unchanged |
| Malformed acknowledgements | 22 | Missing/extra row, wrong opcode, wrong payload size, unknown semantic error, illegal error handle and unexpected handle are refused |
| Invalid new momentum handles | 5 | Zero, missing incarnation, wrong public handle kind and invalid bit patterns are not wrapped/installed |
| Changed existing momentum handle | 1 | Rejected while preserving the existing wrapper |
| Failed current group, with/without existing momentum | 12 | Newly validated pending handles are released; previous completed groups and preexisting momentum objects remain; later updates/groups are not issued |
| Repeated step and checkpoint | 4 | Existing momentum wrapper identity is reused and preserved through state_dict/load_state_dict |
| zero_grad | 8 | Original clear/zero commands and temporary gradient-reference balancing |
| Unsupported dtypes | 4 | Bool, Int64 and complex dtypes remain outside this SGD admission |
| Nonleaf | 1 | Rejected before mutation |
| Invalid state | 5 | Dtype, shape, session, released buffer and unknown field rejected before gradient queries or updates |
| Closure with mixed absent low-precision input | 1 | Called once, gradient mode restored, return identity retained |

The Half overflow exception is exactly:

`RuntimeError("value cannot be converted to type c10::Half without overflow")`

The BFloat16 spelling is exactly:

`RuntimeError("value cannot be converted to type c10::BFloat16 without overflow")`

Ordinary native status 7 or 9 remains `NativeError`; it is not converted to either semantic overflow or overlap. A semantic reply carrying 7/9 in its semantic field is rejected as an unknown schema.

All temporary-gradient references in the successful protocol path are balanced by the original TensorSession release method. Failed-group cleanup exercised actual original Tensor.release, TensorSession._wrap, TensorSession._handle and TensorSession._release_owned_public_reference against a substitute descriptor table. The test substitutes finalizer attachment with a handle record; it does not claim native finalizer or Owner correctness.

## Complete evidence

`actual-v1/COMPLETE_PROTOCOL_CARRIER.json` contains the entire original gzip of all fixture records, including every request and response byte, state identities, exception and release list. It preserves 35,554 compressed bytes and 1,996,687 decoded bytes exactly. A separate actual read verified gzip CRC, ISIZE, EOF, no trailing member/data, both complete hashes, all 159 records, 3,078 frames and 267 SGD requests.

The decoded proof is SHA256 `3d4cdcd115c5a92266b367f0fe45f0b872359061507f1a28679d5c8cd95d5f6a`, Git `38faacf4494d16e9c5735707ea2b60dac6c006e2`. The compressed proof is SHA256 `1775aac47255a6c00fb7ef7bff6cca559385e87cefa52ec584edf0fe8e22dcd9`, Git `94e2975495ce830ce4d6ece2fb3e5fcb68b8df01`. The complete original source relation and original construction code are also preserved.

## Scope

The observed boundary is the **Python client and synthetic public protocol**. Native._parse_response and encode_packet are original, as are the exercised Tensor metadata/release methods. The fake transport supplies responses and stores descriptor/reference bookkeeping; it performs no numerical tensor arithmetic and provides no HIA storage/version/alias, application execution, whole Owner, native EOF/cgroup or numerical qualification.

Cleanup findings cover already validated and wrapped pending handles. Ownership of a handle in a malformed current reply is not inferred. The existing Float64 611303 message remains the parent's spelling `float`; this is preservation of Python behavior, not a new numerical overflow oracle. Real low-precision native correctness remains the separate precision/native task.

The review made no edits to the candidate or parent, no main/ref writes, and no workflow dispatch.
