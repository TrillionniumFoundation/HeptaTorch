# F64 scalar binary VJP and zero-stride view reduction, v2

The final **complete 13-module client + db8ee65f native image** matches the pinned real-Torch reference for **976 original cases and 16 separately frozen controls**. The original observer, input matrices, reference words and comparison policy are unchanged. An explicit new-client qualification driver runs the final population; historical results from the original frozen 12-module client remain separate.

This package closes the recorded numerical and view-interaction differences in these populations. It does not establish a complete PyTorch rewrite or unrestricted view/autograd equivalence.

## Actual results

| Native / client stage | Original binary cases | Additional zero-axis controls | Status |
|---|---:|---:|---|
| 7a8ca500 / original 12 | 608 / 976 | not run | FAIL |
| c6eb0ac6 / original 12 | 906 / 976 | 7 / 16 | FAIL |
| 5cdabf94 / original 12 | 93 / 96 existing zero-stride subset | 13 / 16 | FAIL |
| b2acc883 / original 12 | 949 / 976 | not rerun | FAIL |
| db8ee65f / complete 13 | **976 / 976** | **16 / 16** | **PASS** |

Each original operation has 244 cases; final add, sub, mul and div each pass 244 / 244. The 96-case subset belongs to the original 976. The distinct final population is **992**; repeated executions and diagnostics do not increase that count.

The final controller returned exit 0 with empty stderr in 385.996 seconds. The original population took 381.990 seconds; the additional 16 took 3.695 seconds. All cases returned normally without a cleanup error. Native products, client files, original observer source, matrices and reference artifacts were checked before and after execution.

The c6eb stage left 70 differences: 24 identity/transpose alias cases, 22 div layout cases and 24 zero-stride reduction cases. The b2acc883 stage passed every mul and div case and left 24 identity/transpose cases plus 3 identity/gap cases. The final View/DAG and owned-getter integration closes the remaining cases under the original comparator. All failed stages and complete differences remain archived.

## Frozen oracle and policy

The actual oracle is Python 3.12.16, Torch 2.15.0+cpu, Torch build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, one Torch thread, reported CPU capability AVX512. The fixture source anchor is
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.

The pinned sum kernel effectively dispatches to AVX2 with four double lanes. Ordinary `REGISTER_DISPATCH` leaves its AVX512 entry null; the CPU capability string alone does not identify that kernel. Earlier width-eight failures remain in the prior v1 qualification record.

| Field | Frozen comparison |
|---|---|
| Finite values and infinities | Exact binary64 words |
| Positive and negative zero | Exact sign bit |
| NaN | Both words must classify as NaN; payload/sign may differ |
| Shape, strides, storage size/offset, flags, version | Exact |
| Warnings, exceptions, cleanup errors | Exact |
| Traceback text | Diagnostic only, excluded by the original comparator |

Every case performs three backwards: two retained-graph rounds, then cleared gradients and a third round. The observer records parent views and bases, seed values before and after, retained gradients and metadata. The final driver calls the unchanged `capture_case` and `differences` definitions in [run.py](run.py).

The original [freeze.json](freeze.json) and additional [freeze](zero_axis_controls_v1/freeze.json) remain unchanged. The literal original matrix is [frozen-cases.json.xz](frozen-cases.json.xz); [matrix-receipt.json](matrix-receipt.json) pins its uncompressed bytes. The unchanged `encoded_cases()` regenerates those exact bytes.

## Native changes

### Complete local contributions and scalar reduction

Six existing function bodies are replaced or renamed. `f64binary_broadcast_vjp_v1` and five private helpers calculate complete local F64 contributions before reduction to a scalar parent. The qualified domain has rank at most four and at most 256 elements, with scalar parents on either side of add, sub, mul and div.

The div target derivative preserves the upstream sequence:

`(-grad) * ((self / other) / other)`

It uses two divisions and elementwise negation before multiplication and reduction. Existing native F64 arithmetic helpers perform the calculations. Production numerical work stays in HIA.

The reduction preserves relevant physical layout, four-lane vector grouping, scalar four-way grouping, tail ordering and the 16-step cascade needed for strided inputs. Identity contributions preserve actual seed strides. The direct non-scalar div branch selects the layout of its local derivative computation, including materialized unary negation for the right-parent derivative.

### One expanded zero-stride axis

Three new HIA helpers and only the existing view function's **value block** handle the qualified rank-two public-as-strided case with one expanded zero-stride axis and a unique parent layout. The peer's view prefix, inverse routing and lifecycle changes are preserved.

The native path first reduces the expanded axis using actual incoming gradient strides, then writes each unique reduced storage value once. The additional 16 cases cover both axes, 16-by-16, 64-by-4 and 4-by-64 shapes, dense/transpose/gap seeds, and add/mul. These three helpers create no temporary Tensor objects.

Actual pinned-Torch prehooks establish the former gap mismatch: incoming strides [16, 2] reduced directly match the frozen reference, while reducing a contiguous copy matches the old wrong result. The final View/DAG path preserves the incoming layout until the public-as-strided fallback. No fixture or comparison policy was changed for that diagnosis.

### View and owned getter integration

The final numerical bodies are byte-identical to the b2acc883 mathematical delta. The joint image adds the peer's View/DAG fixes, v7 collector repair, and the upstream uniform-owned gradient getter with frontend cache balancing.

The complete 13-module client retains grad-mode and activation additions. Its `_tensor.py` is
`2b38ff77930d794b68fd61545f66c05fbd47e9f04c128a981be99bdbbeb7fe77`;
`nn.py` is
`5ff6f1b89bee4608533153043996794bdb04391a0b573662cf7f49816aec9e3a`.
Both complete client profiles are archived. The new client recognizes error code 12, but this image excludes the separate no-grad native patch. These 992 results do not qualify that native path.

## Exact source and build

[native/delta.json](native/delta.json) contains six complete before/after replacements, the exact old/new view value block, and three new helper bodies. The aggregate-source applicator verifies every old body and preserves the view's bytes outside that block:

```bash
python3 -I -S -B tests/f64_scalar_binary_vjp_v2/native/apply_delta.py \
  --source /path/to/qualified/basis/runtime.hepta \
  --output /new/source-only/runtime.hepta
```

This emits aggregate source and a source receipt. Module placement, import topology, compiler limits, linking and actual ELF identity are qualified by the complete joint builder at:

`tools/current_runtime/f64_view_owned_binary_joint_v1/`

The final joint cold build has 3,883 functions, 35 objects, the original fourteen limit values, and 32,723 actual external ELF calls, leaving 45 calls of headroom. Its image identity is:

`db8ee65f7864464b40bc52f31efbf567769f1014519f7a43bcdfff1725238f54`

The four products are pinned in the archived final controller request and cold-build records.

Compiler failures are retained. An early helper exceeded 16 block parameters and was corrected without relaxing the limit. Whole-function alpha renaming of the existing binary VJP caused a native compiler rejection, including for the old qualified body; its complete cause was not established. The final change preserves old main-function blocks byte for byte, uniquely names new scalar blocks, and normalizes only private helpers. Independent single-function and complete cold-build results remain archived.

## Verify the published evidence

```bash
python3 -I -S -B tests/f64_scalar_binary_vjp_v2/verify_saved.py \
  --require-final-pass
```

The reader verifies all compressed parts, archive identities and literal member identities, checks frozen source and matrix bytes, and recomputes saved comparisons with the unchanged observer. It links both actual client source profiles to the capture pins and requires final 976 / 976 plus 16 / 16.

Add `--extract /new/evidence-directory` to materialize all archived bytes in a fresh directory. This saved-record verifier executes neither a native process nor a Torch process and makes no native-wire reexecution claim.

[evidence/archives.json](evidence/archives.json) indexes the original oracle, native per-case observations, every request/response trace file, failures, compile diagnostics and final run. No saved-frame read/write bypass or production host numerical fallback was added.

Two early aggregate `results.json` files were absent from their original directories during packaging. Their complete original per-case files remained. Reconstruction using unchanged captured metadata reproduced the exact bytes and SHA256 values already pinned by the original comparisons. Recovered copies are archived separately; [aggregate-recovery.json](evidence/aggregate-recovery.json) records this. Original directories and comparison reports were not rewritten.

The original observer's audit does not by itself prove that every allocation counter reaches zero. Stronger View/owned-getter lifecycle controls form a separate peer qualification. That report is retained with the final profile and is not added to the 992-case count.

## Domains outside this qualification

The specialized scalar reduction's rank/count bounds, general overlapping views, multiple expanded zero-stride axes, other dtypes/devices, higher-order derivatives and broader PyTorch API coverage require their own implementation and qualification.

Relevant semantic sources are pinned PyTorch [SumKernel](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/aten/src/ATen/native/cpu/SumKernel.cpp), [FunctionsManual](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/autograd/FunctionsManual.cpp), and [derivative declarations](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/tools/autograd/derivatives.yaml). Actual pinned Torch observations and the retained qualification records determine the recorded comparisons.
