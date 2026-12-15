# Exact 2077 source recovery

This package reconstructs the HIA program from qualified commit
[`89917308c0df1b0de215e500de9d4cfbadfd5d58`](https://github.com/TrillionniumFoundation/HeptaTorch/tree/89917308c0df1b0de215e500de9d4cfbadfd5d58)
using its unchanged source constructors. The final source has 2,077 functions,
6,533,180 bytes and SHA-256
`faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8`.
Historical qualification is
[Actions run 49476072020](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49476072020).
Fresh source reproduction and compilation do not transfer that historical
runtime qualification to a new execution record.

## Source and implementation

`upstream-source-lock.json` binds 29 restored upstream files, totaling 242,854
bytes, by complete SHA-256 and Git blob identities. No upstream constructor is
modified. No historical evidence archive or application executable is copied
into this package.

| Stage | Functions | Construction |
|---|---:|---|
| Complete parent | 2019 | Existing complete2019 source |
| Typed automatic backward | 2037 | `typed_autograd217_v1/generate217.py` |
| Transpose-copy branch | 2026 | `transpose_copy168_common2019_v1/compose.py` |
| Combined source | 2044 | `combined_transpose_autograd2044_v1/compose.py` |
| Gradient Version/layout correction | 2044 | Exact caller edit and inverse in upstream `source-review.json` |
| Bool copy correction | 2044 | `transpose_copy168_bool2044_v1/compose.py` |
| Retained view chains | 2073 | `typed_view_chain218_v1/compose.js` |
| Gradient metadata draft | 2075 | `gradient_state2075_v1/compose.js` |
| Corrected gradient metadata | 2075 | `gradient_state2075_v2/compose.js` |
| Add output layout | 2077 | `add_layout2077_v1/compose.js` |

Every intermediate complete source is checked against its fixed identity. The
original217 generator is copied unchanged beside its required parent input in
a fresh build directory. The caller-only correction has no standalone runtime
constructor; the entry point verifies its original full caller, repaired full
caller, sole declared text edit, exact parent identity and whole inverse.

Relative to complete2019, the result adds 58 functions and changes nine:

- `command`
- `tensor_row_release`
- `private_tensor`
- `gradient_shape_matches`
- `scalar_previous_dtype_audit`
- `rankn_descriptor_valid`
- `u1542_rankn_adview_base_valid`
- `u1542_rankn_adview_descriptor_valid`
- `u1542_rankn_adview_public_state_valid`

The other 2,010 complete function bodies remain byte-identical. Original
function order, callable parameter/result/effect types, and the nine external
runtime bindings are preserved. Six declaration lines rename parameters or
their entry block; these differences are explicitly recorded in
`complete2019-delta.json`. The same report records every body identity and the
complete parent reconstruction.

Wire217 adds automatic typed view backward and gradient get/clear. Wire218
adds retained view chains and a same-shape Add of two accepted chains sharing
one leaf. The preserved domain is CPU Half/BFloat16, ranks 5 through 64, at
most 262,144 logical elements and up to eight view edges. Each view's parent
must pass the existing contiguous typed-VJP admission; nonempty views must
pass its non-overlap predicate. Empty terminal views are supported. A general
DAG, several Add nodes, different leaves, broadcasting, overlapping parents,
higher-order AD and the complete PyTorch frontend remain outside this scope.
Tensor, Storage, Version and gradient operations execute in native HIA.

## Reproduce

The unchanged transpose constructor also requires one historical
1572-function source: 5,143,093 bytes, SHA-256
`50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102`.
Recover that single source into a new directory:

```sh
python3 -I -B tools/current_runtime/typed_chain2077_recovery_v1/recover_input.py \
  --output /absolute/new/input
```

This uses an isolated Git store, the exact qualified commit, `blob:none`, and
the single declared source path. `--ca-bundle` may supply a trusted environment
CA bundle while retaining certificate verification.

```sh
python3 -I -S -B tools/current_runtime/typed_chain2077_recovery_v1/build.py \
  --parent /absolute/complete2019/aggregate.hepta \
  --original1572 /absolute/new/input/original1572.hepta \
  --compiler /absolute/tools/stack-module-compiler \
  --linker /absolute/tools/generator-session-linker32 \
  --output /absolute/new/reproduced2077
```

The compiler SHA-256 is
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`;
the linker SHA-256 is
`8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417`.
Tools are reused by identity; every application object is compiled fresh.
`--source-only` runs source reconstruction and formal partitioning without a
compiler or linker.

The formal parser must reproduce 22,721 blocks and 89,254 instructions. The
partitioner uses the exact historical `typed_chain2077_add_layout_v1` profile
and produces 38 units. The cold gate compiles all 38 objects and links once,
then requires the resulting 7,999,488-byte executable to match SHA-256
`93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56`.
Process outputs, intermediate programs and inverse reports remain available;
failed runs retain their partial outputs.

## Bounded memory for complete file identities

`identity()` reads every file byte in 1 MiB blocks and retains the original
byte-count, SHA-256 and Git blob SHA-1 fields. The Git digest still includes
the complete `blob <size>\0` header. File size, descriptor identity, modification
time and change time are checked across the read, and the final path must still
refer to the same file. The final whole-input recheck remains required.

`verify_identity.py` reverses the new function and sole added import to recover
the complete original build source with SHA-256
`c9aac79a528ad4fd3ce4e6f29f36d1d5c94809f9cc3649b46e7b6a862b5461ca`.
It compares the original and streamed identities at nine size boundaries,
rejects three changes made during a read, and compares both implementations
in fresh processes against an actual large file:

```sh
python3 -I -S -B tools/current_runtime/typed_chain2077_recovery_v1/verify_identity.py \
  --large-file /absolute/path/to/node \
  --output /absolute/new/identity-check
```

The retained `streamed-identity-observed.json` records a 129,068,136-byte Node
executable with identical results in both processes. Observed peak RSS was
274,648 KiB for the original implementation and 28,628 KiB for the streamed
implementation. This verifies file identity and its memory behavior. It does
not establish why an earlier process was killed, or qualify the complete
default reconstruction or the native application.

## Current validation boundary

`local-build-receipt.json` summarizes a fresh reconstruction, original formal
parser/partition and 39 compile/link processes on the persistent workspace.
The native image reproduces the historical bytes exactly. The record leaves
`runtime_qualified` false: the original44 native children and original30
official reference observations have not been rerun by this build entry point.
Subsequent integration must execute fresh native/reference and regression
gates, especially because nine shared parent functions change. This recovery
does not modify the expand225/repeat226 sources or the default runtime.
