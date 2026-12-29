# R52 floating Parameter and typed Weak/Owner repair

This increment repairs four HIA functions and the Python `Parameter` floating
dtype predicate. It has a reproducible source/build entry, an actual fresh
64-compiler/one-linker build, and 38/38 typed Weak/Owner cases on each original
client. The complete Parameter and PyTorch contracts remain separate acceptance
work; the four known Parameter cast/backward failures are documented below.

## Build from committed inputs

Use Python 3.12+, Linux x86-64 and assertions enabled. From the repository root:

```sh
python3 -I -S -B tools/current_runtime/half_parameter_r52_v1/run.py \
  --output /absolute/path/to/fresh-r52-build
```

The entry restores committed `runtime/retained_cast_r51` through the existing
pinned `r50.py --source-only`, composes all 110 files, restores the fixed tools
from the committed toolchain archive, and calls the unmodified original cold
builder. Every original unit is compiled again. All fourteen original limits
remain unchanged. Every output path must be fresh; no default uses a session
`/tmp` directory.

The executable is `native/heptatorch` below the output. The two clients are
`composition/candidate/client14` and `composition/candidate/canonical-client14`.
The top-level `REPORT.json` records their locations and exact identities. A
successful build reports `PASS_NATIVE_BUILD_ONLY`; it does not execute the new
image or claim behavior-test qualification.

For source composition and the complete original 64-unit source check only:

```sh
python3 -I -S -B tools/current_runtime/half_parameter_r52_v1/run.py \
  --source-only --output /absolute/path/to/fresh-r52-source
```

Existing complete inputs and the exact tools can be reused without unfolding
another base package:

```sh
python3 -I -S -B tools/current_runtime/half_parameter_r52_v1/run.py \
  --base-assembly /absolute/complete110-candidate \
  --base-index /absolute/source-index.json \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --output /absolute/fresh-r52-build
```

`--base-index` is optional. The original compiler/linker identities are always
required, and their options must be supplied together. `apply.py` and `SOURCE.py`
also expose the source-only transformation directly, accepting `--assembly` or
`--base-assembly`, `--output`, and optionally `--base-index`.

## Exact transformation

| Function | Physical unit | Repair |
| --- | --- | --- |
| `rankndetach3227_previous_detach` | `scan3920v1_19` | Initialize the detached leaf owner for dtype IDs 0, 4, 5 and 6: F32, F64, Half and BF16. Storage and Version remain shared. |
| `so_audit_records` | `scan3920v1_21` | Admit the actual typed Weak/Public Hold dtype range through 17; distinguish a geometry record by both private flag 1 and tag 4. |
| `halfclone2806_global_dtype_audit` | `scan3920v1_11` | Use a separate maximum dtype constant of 17 while preserving error code 9 and the other descriptor checks. |
| `dtype_original_object_command` | `scan3920v1_21` | Validate an already published high-rank node completely before opcode 42 creates its Weak reference. Low ranks retain the existing `public_node` path. |

The R51 aggregate changes by **22 instructions and 4 blocks**. No function,
signature or physical-unit import is added. Three new call edges to existing
functions are explicitly listed in `PATCH_SPEC.json`. All 4,451 other function
bodies remain byte-for-byte unchanged on the R51 base.

Complete preimages/postimages are pinned in `functions/`. The materializer
checks unique physical ownership, the exact changed function/file sets and
declared call edges. It verifies an exact inverse of all 110 files, including
the original raw manifest. `FUNCTION_PROOF.json`, `BEFORE_INDEX.json` and
`STATIC_SOURCE_INDEX.json` retain the complete before/after indexes. The original
cold builder checks all 64 units under its original limits; its complete 67-file
source-check output is retained in `SOURCE_CHECK_COMPLETE.tar.xz`.

Each of the three `nn.py` client copies changes only the guard to
`if requires and not data.is_floating_point():`. R51 admits F32/F64/Half/BF16;
complex Parameters requiring gradients remain rejected. The default repository
binding still has its existing F32/F64-only `is_floating_point()` implementation,
so that older profile does not gain new dtype support. Unrelated client bytes,
including compatible SGD overlays, remain unchanged. Inherited assemblies are
accepted only when the complete function preimages and original partition
checks pass, and need their own native build and acceptance measurements.

## Actual build and scope

| Item | Recorded identity or result |
| --- | --- |
| Aggregate | 4,455 functions; 44,258 blocks; 210,768 instructions |
| HIA runtime | 15,605,316 bytes; SHA-256 `eb773ea210acae9a30e117b4edbff90782fe17452c4bd2f16949837d5e9051a0` |
| Native image | 16,728,064 bytes; SHA-256 `b9f3d4c5d38b348c881b0e7af71c93bb79d2a3460d422f23862ccd5b4b492099` |
| Original image limit | 16,777,216 bytes; 49,152 bytes remaining |
| Native build | All 64 compiler processes and one linker process completed with clean EOF and empty stderr |
| Decoded stack | Maximum path 458,096 bytes; 462,192 bytes including the original 4,096-byte reserve |
| Typed Weak/Owner | 38/38 cases on each original client, on this exact image |

The complete typed Weak/Owner population and earlier failures are retained in
[`tests/typed_weak_owner_r52_v1`](../../../tests/typed_weak_owner_r52_v1).

The preceding `1d00d641…` two-function image measured **29/33 Parameter cases per
client**. Four known cast/backward cases remain, involving Half/BF16 strided
Parameter casts and the existing F32 Parameter-to-F64 backward path. Their
complete failures are tracked by
[`tests/python_half_parameter_r52_v1`](../../../tests/python_half_parameter_r52_v1).
The newer cast repair is a separate increment. Its candidate results and the
preceding image's 104-case live-Owner passes do not qualify this image.

`run.py --source-only` was actually executed with an existing R51 assembly. All
110 files and original 64-unit constraints passed, and its source matched the
reference runtime above. The formal materializer's 65 HIA files are identical
to the actual cold-build input. Only the manifest profile name differs:
`half_parameter_r52_v1` versus the recorded `half_parameter_typed_owner_r52_v3`.

## Complete evidence

`evidence/typed_owner_v3/COMPLETE_NATIVE_BUILD.tar.xz` retains **239 complete
members**, including all 200 native build files, the additional original builder
and stack-inspector scripts, original outer process streams, executed source
controller and function inputs, complete source proof/index records, changed
client files, the original source-check archive, and the source-only entry
execution. `NATIVE_BUILD_INDEX.json` binds all 70 actual build inputs to retained
bytes. The archive is 9,454,264 bytes, SHA-256
`ea2d0fb41a9f964b48a687cd9e33efae95eaa49131ba1576915f0434042d3f7b`.

```sh
python3 -I -S -B tools/current_runtime/half_parameter_r52_v1/readback_build.py
```

`NATIVE_BUILD_READBACK.json` records the completed independent readback: every
archive member, all 64 source/object pairs and fourteen limits, decoded machine
stack frames, the reconstructed complete ordered linker request, its executable
stdout, and all 65 clean terminal records. The reader starts no compiler,
linker, executable or numerical fallback.

`readback_live_owner.py` separately reads a complete pair of original 104-case
probe directories. It verifies every transport frame and actual Owner reply,
matches ordered native export payloads, and independently recomputes the exact
dyadic cast-adjoint bytes. It is not part of the default build and never transfers
passing observations between executable hashes.
