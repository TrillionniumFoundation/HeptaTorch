# Combined HIA memory-format candidate: 1,313 functions

The complete aggregate adds clone(memory_format), is_contiguous(memory_format), and contiguous(memory_format), together with the narrow public typed-detach prerequisite. Source SHA256 is `95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce`; the independently built x86-64 image is `2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877`. The three request opcodes are 143, 144 and 145.

Every original function is preserved byte for byte except command and command_argument. The latter extends the existing detach opcode19 admission only to public dtypes4/5/6; it retains the private dtype3 rejection. The new dispatcher preserves the entire old command body under one explicit fallback alias. All twelve independently reviewed layout kernels are included without body changes.

## Actual verified scope in this increment

| Check | Actual result |
| --- | --- |
| Source construction, job 1a267a8a262-10ced-b336 | Entire typed parent and original1300 restored; all three complete independent candidates reconstructed exactly. |
| Own cold build, job 1a267af1eb8-10ced-b383 | 26 fresh native objects and one link process completed; all source, object, stack, tool and resource checks retained. |
| Relocated build, job 1a267b69450-10ced-b3e8 | Two actual CLI processes and 27 native-tool processes; all26 complete objects and the entire image equal the first build. Two deliberate original-source reads were refused by a Python audit hook. |

The relocated test used a minimal repository containing the actual source and provided tool binaries. Every declared build input belonged to that relocated tree. The test did not trace native OS file system calls. Complete source, controller inverses, process authority, build reports and input identities are included under `evidence/memory-formats1313-source-cold-portable-20261211`. Compiler/object/image bytes remain external; BUILD.md gives the exact source build route and tool pins.

## Declared finite implementation domain

The implementation covers the existing rank0–4 tensor representation and public dtype codes0/1/2/4/5/6. F32 backward uses the existing CloneBackward17 path. Channels-last conversion applies to rank4. Channels-last-3d remains outside the current rank domain. The source function count is not an upstream API completion count.

| Request | Format mapping and result behavior |
| --- | --- |
| 143 clone | 0 contiguous, 1 preserve including frontend None, 2 channels-last rank4. Always constructs independent storage. Format3 is rejected in the current rank domain. |
| 144 is_contiguous | 0 contiguous, 1 preserve uses ordinary contiguity, 2 channels-last. Format3 is false for rank0–4. Successful queries preserve tensor/storage/version/gradient state. |
| 145 contiguous | 0 contiguous; 1 preserve succeeds when already contiguous; 2 channels-last. An already matching tensor returns the same tensor with an acquired public reference. A conversion creates independent storage. Format3 is rejected in the current rank domain. |

Requests use eight u64 words: opcode, public tensor handle, format and five reserved zero words. Existing tensor reply conventions apply to143/145;144 returns the Boolean query result. Per-operation source contracts and kernels define the distinct refusal priorities.

The source contract records the source generation stage. Runtime qualification has separate contracts and reports. This increment establishes source construction and build reproducibility. It does not transfer any parent or independent candidate numerical qualification. The fixed PyTorch2.15.0 target at31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 remains2590 native schemas,688 derivative entries and17 system areas, with no full-contract closure claimed here. The canonical default800 remains unchanged.

## Source verification and builds

`project.py` exposes verify_inputs, verify_source, recover_parent and recover_typed_parent for the frozen qualification environment. Its provenance inputs retain exact original locations and hashes; replaying those historical source-admission proofs requires those original inputs. The portable build commands use the included complete aggregate and supports, and do not require that historical source tree. See BUILD.md.
