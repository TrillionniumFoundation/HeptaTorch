# Reconstructable F64 View, gradient ownership, and binary VJP union

This package reconstructs the native image qualified by the fixed F64 binary and
View/ownership matrices. It starts from the published 3,878-function r39 source
basis, applies an exact whole-function and module-layout delta, and cold-builds
all 35 compilation units with the frozen HIA compiler and linker.

| Product | Pinned identity |
| --- | --- |
| Native ELF | db8ee65f7864464b40bc52f31efbf567769f1014519f7a43bcdfff1725238f54 |
| Runtime source | 60d443f75fcf73f1dae0f09a9a3e6cd2f8de24dbcd76e571141d22932c8ae70e |
| Manifest | 94f428219e6c5ded4a913f4f44c9fefcfb59e0d1c65d50ad86d2e721328bb37b |
| Source functions | 3,883 |
| Native compilation units | 35 |
| ELF bytes | 14,606,336 |
| Actual undefined-symbol relocations | 32,723 of 32,768; 45 remaining |

All 14 builder limits retain their frozen values. The default runtime selection
is unchanged. The 17 global PyTorch rewrite gates remain HOLD; the claims below
cover the frozen matrices and source identities recorded here.

## Behavior repaired

The scalar-parent F64 add/sub/mul/div VJP path computes each complete local
contribution before applying the pinned reduction order. Identity gradients
preserve their strided input traversal. The targeted public as_strided
zero-axis path performs the bounded axis reduction without allocating temporary
Tensor objects. The division VJP retains its two divisions and its required
contribution layout.

The View layer admits its qualified reshape/transpose graph paths, processes
view mappings before leaf accumulation, and preserves the distinction between
ordinary inverse aliases and public as_strided scatter. Internal inverse aliases
have Storage/Version ownership without an unpublished public obligation.
Collector deferral avoids rejecting a held view while a sibling is queued.

The public gradient getter is the exact upstream
[owned-gradient repair](../grad_owned_f64_dag_r39_v1/) from commit
d93fed2469548c99caad4ca81c94efc00f7d7a50. The matching Python companion releases
each newly acquired public reference when reusing its cached wrapper. This union
uses that existing getter contract and its qualified 13-module client.

The generic source delta contains 18 same-name replacements, five removed old
helper names, and ten added/new helper names: a net increase of five functions.
Every other one of the 3,855 original function bodies is byte-identical. The
delta records the exact final function order, import/export prefixes, and module
placement. It changes seven existing units and adds one small low-level unit;
27 units are copied byte for byte. No placement search runs during reconstruction.

## Fixed native qualification

The corresponding test packages carry the complete frozen observers,
references, native captures, wire logs, and comparison policies.

| Same-image qualification | Result |
| --- | --- |
| Original F64 binary VJP matrix | 976 / 976 exact |
| Additional fixed zero-axis branch controls | 16 / 16 exact |
| Buffer, Storage/Version ownership, and direct View matrix | 110 / 110 exact |
| Additional real-Torch getter/clear/replacement controls | 12 / 12 exact |
| Atomic wire controls | 8 / 8 |
| Forward release-order controls | 4 / 4 |

The 992-case F64 run used the final 13-module client, kept the original fixtures
and references unchanged, and reported zero cleanup errors. The View/ownership
runs returned all six object-kind counts to their calibrated initialization
values. These results are recorded by
[the F64 binary package](../../../tests/f64_scalar_binary_vjp_v2/) and
[the Buffer/View ownership package](../../../tests/python_nn_buffer_view_owned_v2/).
Other historical qualification records retain their original image/client
identities.

The separate F32 no-grad backward-edge repair is an independent source layer.
It is not part of the image above.

## Rebuild from the public frozen basis

Run from a repository checkout with Python 3 and the original verified
scientific-atoms archive:

    python3 -I -S -B tools/current_runtime/f64_view_owned_binary_joint_v1/build.py \
      --archive /absolute/path/scientific-atoms.tar.xz \
      --output /absolute/path/new-output

The output directory must be absent. The archive and the upstream source
capsules are verified by the published
[r39 reconstruction entry](../f64_joint_native_r39_v1/). Its
[selective materializer](../joint3892_developer_v1/) obtains the frozen source,
support code, compiler, and linker without expanding the historical evidence
tree.

A frozen packet directory can be supplied with --packet instead of --archive.
The defaults locate all upstream packages beside this directory. The CLI also
accepts explicit --r39-builder, --materializer, --partition, --union-source, and
--f64-partition paths for a separately materialized checkout.

An existing public r39 output can be reused explicitly:

    python3 -I -S -B tools/current_runtime/f64_view_owned_binary_joint_v1/build.py \
      --r39-output /absolute/path/verified-r39-output \
      --output /absolute/path/new-output

That mode verifies the complete source and frozen toolchain identities again,
and still recompiles all 35 final objects. The report distinguishes the reused
basis from a fresh invocation of the complete r39 entry.

The final products are:

- cold/heptatorch
- cold/runtime.hepta
- cold/manifest.json
- cold/build.json

The entry compares all 35 object files and the complete linked ELF against
EXPECTED.json, checks the actual ELF relocation count, and saves every command,
stdout, stderr, exit status, and before/after input identity. Executed Python
tools are bound to the exact indexed path/content; the native builder also
requires the pinned stack inspector, compiler, and linker.

The source stage is independently usable:

    python3 -I -S -B tools/current_runtime/f64_view_owned_binary_joint_v1/apply_delta.py \
      --base /absolute/path/r39-output/joint \
      --output /absolute/path/new-source-output

Its result is source validation only. The full build entry supplies the cold
compiler/linker, object, stack, and ELF gates.

## Reproduction records and earlier failed attempts

The successful public entry reconstructed the basis from the original archive,
then reproduced all 35 final objects and the whole db8ee65f ELF byte for byte
in 40.247 seconds. The native binary and Torch were not executed by the build
entry; the fixed qualification runs above are separate records.

validation/public-cold-v3.json.gz contains the complete compact build records.
validation/initial-native-cold.json.gz preserves the original candidate cold
build. The first two public-entry attempts are retained in separate archives:
the first had a log/output directory collision, and the second omitted the
frozen stack inspector from the minimal source checkout. Both passed the
upstream r39 and exact source stages and failed before invoking the final
candidate compiler. The final entry moves phase logs into phases/ and binds and
copies the stack inspector explicitly.

validation/entry-rejections.json records refusal of an unindexed upstream
builder path/content before any child phase runs. The compressed records use
the documented JSON/base64 format accepted by verify_records.py; that reader
checks every embedded byte count and SHA256.

INPUTS.json pins every local tool invoked by build.py and all delta data.
FILE_INDEX.json additionally indexes the complete published package, excluding
itself to avoid a recursive identity definition. No large native binary or
historical 2-GB evidence tree is duplicated in this package.
