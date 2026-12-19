# Versioned public Tensor Storage serialization

`HTSTOR01`, version 1, serializes the complete requested Storage allocation belonging to one live public Tensor. It is a normal request/response API. The caller supplies a public Tensor handle, never an address or a foreign-process identifier.

The 96-byte little-endian request consists of four header words followed by eight command words:

| Words | Value |
| --- | --- |
| Header | ASCII `HTSTOR01`, command count `1`, byte size `96`, version `1` |
| Command | `96`, live public Tensor handle, query `3`, then five zero words |

The ordinary response record returns the Storage byte count and exactly that many payload bytes. The payload starts at the beginning of the Tensor's own Storage, including initialized holes and bytes before or after a view's logical span. It excludes the allocator's alignment padding. A zero-numel Tensor may still have a nonempty Storage; a genuinely empty Storage yields an empty payload. The existing response capacity limit remains enforced before any bytes are copied.

The complete `HTORCH03`, `HTOPT064`, and `HTINSP01` entry and frame bodies remain as private whole-body fallbacks. Their valid and invalid requests retain their old behavior, including the old query-3 refusal. Only the separately selected new version accepts Storage query 3. Header/version/size failures use 100; unsupported selectors use 7. Existing public-handle, reserved-word, generation, view refresh, Tensor/Storage/Version, ownership, finish-command and error-order checks remain in the whole original typed path. Internal allocation inconsistencies use 9; insufficient response space uses the original code 3.

The implementation verifies the live Tensor's Storage and Version bindings, bounds the allocation against the runtime-owned arena, verifies the requested size and aligned extent, and copies only initialized requested bytes. The original allocator zero-initializes every requested allocation, migrations preserve bytes, and the only other requested-length update shrinks a live allocation. The source audit retains all complete allocation and lifetime bodies and records the whole row-update census. It does not execute or synthesize runtime state.

The parent is the exact 3748-function `be923898...` source, including both ordinary view-retainer lifetime fixes. Only `entry` and `frame_valid` change; eleven private bodies are added. Ten full private-function inverses, two full selector inverses, the whole parent-source inverse, all function grammar/SSA/call checks, the original namespace-aware projection, and the original 32768 relocation-site partition limit remain enforced.

Run the complete source gate with `python -I -S -B compose.py --parent <exact3748> --basis-package <closed87> --basis-inputs <closed3> --output <new-directory>`. The basis package is the unchanged `tools/current_runtime/combined_optimizer_inspection_v1` package at `dbeef1c152a2f32221a42dc25367cdf53d6db982`; the input lock records all 87 files and three complete HIA inputs. Every original producer phase retains its 1200-second limit. No compiler, native program, Torch collector, process-memory reader, or Owner capture runs in this source gate.

Native Storage qualification is pending. Original 14-field/Owner/full35 qualification remains open. Successful source checks do not transfer previous numerical qualifications to the new image.
