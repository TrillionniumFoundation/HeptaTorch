# Ordinary unary API: complete fixed90 replay

This public package adds Tensor.abs(), Tensor.absolute(), Python abs(Tensor),
Tensor.square(), Tensor.reciprocal(), and the corresponding four top-level
functions. All numerical work uses the existing HIA image; this patch adds no
host numerical fallback and changes no HIA, ABI, compiler, native default, or
full-acceptance gate.

Run from an isolated Python environment with the standard library:

    python3 -I -S -B verify.py --output /absolute/new/output

The entry restores every original source and record, reproduces both complete
three-file byte/AST inverses, replays all 270 native sessions and 9,900 frames,
and repeats the exact comparison with the single fixed Torch reference.
It executes neither the native image nor Torch during this replay.

## Fixed population and observed results

The unchanged population contains 90 cases: F32 and F64, nine method/function/
builtin entry points, and five scalar/empty/vector/matrix shapes. The reference
is pinned Torch 2.15.0+cpu at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e.
All 90 reference bodies returned. Actual native and Torch streams, exit states,
all individual observations, and all comparison fields are retained.

| Population | Exact cases | Exact fields | Native sessions | Frames |
| --- | ---: | ---: | ---: | ---: |
| Original API | 0/90 | 2,952 | 90 | 1,440 |
| Initial candidate with incorrect abs routing | 70/90 | 11,664 | 90 | 4,230 |
| Corrected candidate | 90/90 | 11,664 | 90 | 4,230 |

The first candidate incorrectly routed abs through wire operation 18 (sign).
The corrected source routes it through operation 26 (absolute value). Square
uses 16 and reciprocal uses 17. Every original failed case and the original
frozen plan are preserved. The plan's initial reference to operation 18 is a
historical, incorrect implementation annotation; the cases, observer, policy,
and reference remain unchanged. source-v2/routing-correction.json identifies
the correction and pins the preserved original fragment.

The fixed tests compare exact raw floating-point words, including signed zero
and reciprocal infinities, shape, strides, storage offset and size, version,
flags, independent output storage, mutation visibility, and release/survivor
behavior. The changes add five Tensor methods, four function wrappers, and
exports; all previous AST nodes and the other nine modules are unchanged.

## Scope

This finite result covers ordinary no-autograd contiguous F32/F64 input of
rank 0 through 2 for the frozen values and shapes. Autograd, out/in-place forms,
other dtypes/ranks/layouts, general NaN behavior, arbitrary magnitudes, and
general PyTorch compatibility remain open. All 17 broad acceptance gates stay
open/HOLD. This is not a full PyTorch qualification.

The reused HIA runtime has SHA-256
6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066;
the native image has SHA-256
791dffd64233d11c43c6386660cc9a52d504913a2bed4bdce8ad02c305522545.
No new cold build or full qualification runs are represented here.

## Record layout

archive-index.json pins canonical base64 parts of one complete XZ/PAX archive.
Its manifest maps every original logical file, byte count, SHA-256, mode, and
historical physical identity to a complete content-addressed blob. verify.py
restores fresh files and verifies bytes, modes, source stability, process
terminals, complete wire traces, and unchanged comparison outputs.

code/ includes the original and both candidate clients and every frozen input;
reference/ contains the complete single Torch capture; native/ contains all
three real native populations; controls/ preserves every local terminal,
including the initial static-preparation failure. Private H transport
connection metadata remains in the durable private workspace record; the
public package contains a terminal projection and the exact oracle bytes.

PyTorch source snapshots and its license are included as original upstream
reference material. No original35, source33, compiler, or default promotion is
performed by this entry.
