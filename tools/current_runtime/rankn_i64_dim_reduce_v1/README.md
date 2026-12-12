# Native HIA rank-N I64 single-dimension reductions

Opcode 151 adds CPU no-gradient I64 `sum`, `prod`, `amin` and `amax` along one
signed dimension for ranks 0–64. It supports negative axes, both keepdim values,
scalar dimension semantics, zero-size axes and noncontiguous or broadcast input
layouts. Successful results have fresh canonical C geometry, independent data
Storage and Version. The exact finite interface is in [PROTOCOL.md](PROTOCOL.md).

The complete **1,394-function** source has passed two independent cold native builds with
**27 freshly compiled objects**, **28 clean compiler/linker processes** and a
**5,922,816-byte Linux x86-64 executable**. Both builds reproduce all 27 objects and the executable byte for byte. The complete
[native qualification](../../../tests/rankn_i64_dim_reduce/README.md) and its
independent original-record replay have passed all 1,334 fixed-Torch inputs,
108,368 valid-axis selections, 480 invalid-axis requests and the separate
allocation-failure/recovery gate. This establishes the documented finite
interface; it does not establish full upstream API compatibility.

## Complete source preservation

The parent is the exact 1,383-function source
`d1ed82a31f372755f1fbf29ef7418f12670140d8e5dbd917cdcbd32b6d577edf`.
Only its outer `command` body changes. All **1,382 other parent function bodies
are byte-identical**, including complete opcode 147–150 implementations. An
exact renamed copy preserves the old dispatcher. Eleven functions are added.

The [portable composer](compose.py) reconstructs the pinned parent, checks the
complete replacement and added bodies, verifies the exact dispatch/response
transformations, and proves that removing the new tail and restoring the old
dispatcher recreates every byte of the parent. Direct and transitive inputs
are hashed before and after construction. The [source receipt](evidence/source-admission.json)
includes the inherited composition proof. No copied large aggregate is needed
in this source package.

The reduction maps each C-logical output position to the corresponding input
positions along the selected dimension. Every input load resolves its real
rank-N strides with `rankn_checked_linear_offset` and the live Storage capacity.
Every output store is also checked against its real geometry. I64 sum/product
reuse modulo-2^64 arithmetic; extrema reuse signed comparison. Identity fills
and empty outputs do not inspect input element addresses.

The existing constructor owns output allocation and release. Temporary
geometry holds are captured immediately after allocation; rank 0–4 geometry is
copied inline and its hold released, while higher-rank outputs retain their own
private geometry. The input gains no new ownership or history edge.

## Actual build and retained first failure

The first candidate reached the compiler and failed in one new function: its
entry and final validation blocks both defined the SSA name `valid`. Independent
compilation of all eleven new bodies isolated that single failure. Renaming the
entry result and its branch operand to `admission_valid` made that body compile.
No instruction, call, branch edge, arithmetic or function signature changed.
All other 1,393 complete bodies remain identical between the failed and fixed
candidate. The composer now also rejects duplicate instruction-result names in
new functions.

The original full candidate, failed module, actual compiler output, per-function
diagnoses and exact repair proof are retained in
[first-compiler-failure.tar.gz](evidence/first-compiler-failure.tar.gz) and its
[receipt](evidence/first-compiler-failure.json). The v2 cold build starts from a
fresh directory and reuses no compiled object. The failure is not counted as a
successful build or native execution.

| Check | Current observed result |
| --- | --- |
| Complete 1394→1383 source inverse | PASS, all 1,382 other parent bodies unchanged |
| Original failed-to-fixed source comparison | Only the new tensor function's SSA identifier changes |
| Complete partition | PASS, 27 units; existing limits unchanged |
| Complete cold compile and link | PASS, [build receipt](evidence/cold-build.json) |
| Independent second cold build | PASS, all 27 object files, module sources and ELF are byte-identical; [comparison](evidence/independent-cold-comparison.json) |
| Required stack | 168,608 bytes including unchanged 4,096-byte reserve |
| Fixed-Torch reference | 1,334 actual fixtures; 108,368 valid-axis selections and 480 invalid-axis observations |
| Independent native numeric/layout/ownership qualification | PASS, 107,776 matrix outputs; 592 expected empty-axis errors; 11,052 complete frames independently replayed |
| Actual allocation failure and recovery | PASS, 16 native OOM refusals with complete Owner rollback; 64 recovery reductions and independent replay |
| New-image inherited regressions | PASS, 1,656 Tensor cases / 25,019 frames and 423 finite legacy coexistence frames |
| Additional original-parent opcode absence and wider geometry controls | Separate from the completed finite qualification above |

## Reproduce the complete build

Use CPython 3.12 and the fixed native tools:

| Tool | SHA-256 |
| --- | --- |
| `stack-module-compiler` | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| `stack-linker-session` | `761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e` |

Run from the repository root with new output directories:

```sh
dim_reduce_output=/absolute/path/to/new-dimension-reduction-build
dim_reduce_compiler=/absolute/path/to/stack-module-compiler
dim_reduce_linker=/absolute/path/to/stack-linker-session
dim_reduce_builder=tools/current_runtime/integrated_is_set_to1317_v1

python3.12 -I -S -B tools/current_runtime/rankn_i64_dim_reduce_v1/compose.py \
  --output "$dim_reduce_output/composed"

python3.12 -I -S -B "$dim_reduce_builder/partition_portable.py" \
  --runtime "$dim_reduce_output/composed/aggregate.hepta" \
  --rng "$dim_reduce_builder/rng03.hepta" \
  --owners "$dim_reduce_builder/owners.hepta" \
  --name rankn-i64-dim1394-v2 --prefix rankn_i64_dim1394 \
  --output "$dim_reduce_output/source"

python3.12 -I -S -B "$dim_reduce_builder/build_portable.py" \
  --manifest "$dim_reduce_output/source/manifest.json" \
  --source-root "$dim_reduce_output/source" \
  --compiler "$dim_reduce_compiler" --linker "$dim_reduce_linker" \
  --output "$dim_reduce_output/native"
```

Source SHA-256:
`1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90`.
ELF SHA-256:
`96e86769bc8df9bb3f1c8eac27246746759de1da549b1c7824ac6c34bb219c07`.

This package does not close mixed-dtype or floating-point reductions, general
autograd, device execution, out/in-place variants, multiple-dimension APIs or
full upstream declaration parity. Whole-PyTorch rewrite completion remains
false; qualification is reported only for the finite interface actually run.
