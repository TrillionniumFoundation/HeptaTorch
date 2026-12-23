# Rank-N runtime capacity recovery (r41, v20)

This package reassigns complete functions between compilation units. It frees **696 external-call slots**: the actual ELF census decreases from **32,764 to 32,068**, leaving **700** of the unchanged 32,768 slots available.

The complete 13,104,209-byte runtime is unchanged (d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee). All 3,964 function bodies, their global signatures, both support units, the compiler, linker, build tools, and all 14 resource limits retain their original bytes or values. The frozen 222-step plan moves a net 941 functions and changes 38 unit files, with 42 units retained.

## Static source transform

The seven-file package is INPUTS.json plus its six indexed files: apply.py, CONTRACT.json, functions.json, manifest-before.json, manifest-after.json, and unit-layout.json.gz.b64. The functions.json file is exactly {} plus its final newline. The applier additionally rejects any contract that declares function changes or different aggregate bytes.

Use absolute paths and fresh, disjoint output directories:

~~~bash
python3 -I -S -B tools/current_runtime/rankn_capacity_r41_v1/apply.py \
  --basis /absolute/repo/build/source-v19-complex \
  --output /absolute/repo/build/source-v20-capacity

python3 -I -S -B tools/current_runtime/rankn_capacity_r41_v1/apply.py \
  --basis /absolute/repo/build/source-v20-capacity \
  --output /absolute/repo/build/reversed-v20-capacity --reverse
~~~

Both directions have been executed. All 46 restored source/tool files match the original complete bytes. Each run preserves its inputs and output identity checks, including nine physical file fields. The manifest keeps the frozen search plan's complete metadata; its descriptive name is therefore unchanged.

| Binding | SHA-256 |
| --- | --- |
| Before manifest | 5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0 |
| After manifest | b02d2a50e6c342e738384af5e804715fcae9f566ba8392466eceebf17a441d4d |
| Complete runtime, both directions | d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee |
| Qualified cold image | af8e47450d383ae7a8f0755e3dc737a03e60fd1275ae0bd9bafbb4e536470aca |
| Static package index | c8ec206c9dd9a77b480c78ff5e115987748d20fd91b7895b5c843d5feed70e80 |

The source-proof.tar.xz archive retains the exact search-04 plan, original independent verifier and report, a second ordered owner/call-census replay, the complete 3,964-function byte index, and all source/resource checks. It has a complete member index and was read back against every original byte. The optional freeze.py regenerates the static package from the exact v19 source and those frozen plan files; static application itself does not run a search.

## Fresh native qualification

The new image was produced by **42 fresh compiler processes and one linker process**, with no object reuse. Every source, object, process input, stdout and stderr was rehashed against its native build receipt. Maximum object size is 823,064 bytes; link input is 18,537,796 bytes; image size is 15,028,224 bytes. Maximum stack path is 403,904 bytes, or 408,000 bytes including the unchanged 4,096-byte reserve.

The unchanged original legacy.py then ran against that exact image and the unchanged 13-module complex-v19 client:

~~~bash
python3 -I -S -B tools/current_runtime/rankn_f64_entry_r41_v1/legacy.py \
  --repository /absolute/repo \
  --client /absolute/repo/build/rankn-f64-complex-v19-client/heptatorch \
  --native /absolute/repo/build/native-v20-capacity \
  --output /absolute/repo/build/legacy2130-v20-capacity \
  --timeout 900 --supervisor-children proc-stat
~~~

All **2,130 numerical cases and 14 protocol cases** passed: 358,756 fields, 2,134 native sessions, 194,354 frames and 206,267 commands. All 23 original phases, 10 explicit proc-stat supervisor controls, and 2,114 saved-frame replay cases passed. The original observers, expected values and execution suffix were preserved; floating-point tolerance remains absent and NaN/signed-zero normalization remains disabled.

The proc-stat adapter is explicitly selected. It preserves the original supervisor's full inverse and owned-child identity, cleanup, EOF, subreaper and ECHILD checks; the executed adapter is not described as the original supervisor's unchanged source.

A separate postcheck rehashed all 194,354 request/response frames from the original binary streams, rechecked 2,134 transports, 217 inputs and 13,031 accepted products with their nine physical fields, and verified all 26 accepted tree memberships. QUALIFICATION.json identifies these complete reports.

The full cold/legacy raw evidence is packaged as evidence/capacity-v20.tar.xz, with an internal member index and an excluded-product index. Rebuildable native images, objects and HIA source copies are excluded with exact byte/SHA identities; original observations, request/response streams, replay results, process records and supervisor controls are retained. The evidence/capacity-v20-receipt.json file records complete archive readback.

## Scope

This increment recovers compilation/link capacity while preserving existing runtime semantics. Its qualification is the explicit population above; it does not claim additional PyTorch API coverage or completion of the full PyTorch rewrite. Subsequent semantic extensions require their own source delta and qualification.
