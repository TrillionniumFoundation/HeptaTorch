# Reconstructable F32 no-grad backward-edge repair

This package reconstructs the independently qualified F32 no-grad repair from
the published r39 source basis. Four complete function replacements preserve
the remaining 3,874 bodies. The original 34 compilation units and all 14 builder
limits remain fixed.

| Product | Pinned identity |
| --- | --- |
| Native ELF | 484585899910508bda6dd69cbb39ab46a46e6f555778c0971e0ab2d6988ca6ee |
| Runtime source | ab61a2b5cc01a3869baf99f3bb3593320391930e0d55a723eadc6274e56f5449 |
| Manifest | 8a1fd08bb5a01d5aa8538af6d2c1a130cfdc0c276da7c6c7384dc50463add325 |
| Source functions / compilation units | 3,878 / 34 |
| Actual ELF undefined-symbol relocations | 32,646 of 32,768 |

The default runtime is unchanged. The 17 global rewrite gates remain HOLD.
This package establishes the bounded F32 behavior and reconstruction below.
F64 no-grad view construction and its separate typed backward paths remain
open in this image.

## Behavior and protocol

The ordinary backward and partial-backward admission paths now distinguish
raw requires_grad from an available backward edge. After the existing
valid-handle checks, a tensor with no requires_grad or a no-grad-created view
without an explicitly enabled independent edge is rejected with status 12.
The companion Python layer maps that status to the recorded Torch RuntimeError.
The older status 11 keeps its historical-accumulator meaning.

Explicit requires_grad_(True) on a no-grad-created view preserves its creation
flag and enables the independent-edge bit. The descriptor flags change from
9 to 11; ordinary view/source relationships and version state remain intact.
Disallowed changes to a non-leaf tensor use the separate status 13 and the
matching Python error mapping.

The exact replaced functions are:

- dtype_original_backward_execute
- dtype_original_partial_admit
- leaf_requires_grad
- dtype_original_leaf_requires_grad

The native delta preserves all other bodies and only reconstructs the changed
unit layouts 14, 17, and 21. It adds no functions. The original
history_accumulator_check body is explicitly checked unchanged by the source
generation receipt.

## Fixed qualification and limits of the claim

The original frozen 24 controls matched Torch exactly: 24 / 24. All 16 F32
cases in the original 32-case view matrix also matched exactly. All 56 sessions
returned object counts to their calibrated baseline and had no cleanup errors.
The 16 F64 cases retain their observed failures and are not counted as passed.

The copied qualification summary is validation/qualification-v3.json.
The complete source, frozen observers, reference observations, client error
mapping, wire captures, and comparisons belong to the separate
[grad-mode qualification package](../../../tests/python_f64_grad_mode_v1/).
The qualified observations used the pinned Torch and CPython 3.12 environment
recorded by that package. Neither changing the reference data nor broadening a
comparison tolerance is part of this repair.

This image is independent of the
[F64 View/owned-gradient/binary union](../f64_view_owned_binary_joint_v1/).
Later joint candidates retain their own source identities and qualification
records; their results do not change this package's bounded claim.

## Rebuild from the original frozen archive

Run from a repository checkout with Python 3:

    python3 -I -S -B tools/current_runtime/f32_no_grad_edge_native_v1/build.py \
      --archive /absolute/path/scientific-atoms.tar.xz \
      --output /absolute/path/new-output

The output directory must be absent. The entry first invokes the published
[r39 reconstruction entry](../f64_joint_native_r39_v1/), whose
[selective materializer](../joint3892_developer_v1/) validates and obtains the
original compiler, linker, source, and stack inspector. It then applies the
exact four-function delta and rebuilds all 34 objects.

A verified frozen packet directory can replace the archive with --packet.
Explicit --r39-builder, --materializer, --partition, --union-source, and
--f64-partition arguments support separately materialized upstream packages.
Executed Python input paths are bound to their indexed content.

An existing verified r39 output can be reused explicitly:

    python3 -I -S -B tools/current_runtime/f32_no_grad_edge_native_v1/build.py \
      --r39-output /absolute/path/verified-r39-output \
      --output /absolute/path/new-output

This mode verifies the source and toolchain again and still compiles all 34
final objects. The report distinguishes reuse from a fresh r39 reconstruction.

The final products are cold/heptatorch, cold/runtime.hepta,
cold/manifest.json, and cold/build.json. EXPECTED.json pins every object and
the final ELF. The entry checks byte equality and the actual relocation count,
and preserves commands, stdout, stderr, terminal results, source receipts, and
input identities.

A source-only application is also available:

    python3 -I -S -B tools/current_runtime/f32_no_grad_edge_native_v1/apply_delta.py \
      --base /absolute/path/r39-output/joint \
      --output /absolute/path/new-source-output

Source application is only one gate. The full entry performs compiler, linker,
stack, object, and ELF verification.

## Reproduction and historical records

The public entry was actually run from the original archive into a fresh
directory. It reconstructed the r39 basis, applied the delta, and reproduced
all 34 objects and the complete 48458589 ELF byte for byte in 35.817 seconds.
All phases exited successfully and the recorded input identities stayed fixed.

validation/public-cold-v1.json.gz carries the compact public cold-build
records. validation/initial-native-v3.json.gz preserves the original candidate
build, while validation/initial-native-v2.json.gz preserves its earlier
two-function stage. validation/status11-source-prototype.json.gz records the
earlier source-only proposal that used status 11. That proposal was withdrawn
after the status audit and was never compiled or executed as a candidate;
it is excluded from every production source delta in this package.

The compact archives use JSON containing base64 byte payloads and per-file
sizes and SHA256 values. verify_records.py checks every embedded payload and
can optionally extract it into an absent directory:

    python3 -I -S -B tools/current_runtime/f32_no_grad_edge_native_v1/verify_records.py \
      tools/current_runtime/f32_no_grad_edge_native_v1/validation/public-cold-v1.json.gz

INPUTS.json binds every local tool invoked by build.py and its delta data.
FILE_INDEX.json additionally indexes every published file except itself.
No large native executable or historical evidence tree is duplicated here.
