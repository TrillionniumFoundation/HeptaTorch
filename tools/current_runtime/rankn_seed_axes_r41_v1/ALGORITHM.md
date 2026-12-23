# High-axis external seed reduction

This increment is cumulative over V21. It changes exactly `r41_rankn_f64_seed_domain` and `r41_rankn_f64_reduce_seed_axis`; the other 3962 complete function bodies, all function signatures, and the module dependency graph remain unchanged. Existing descriptor, shape, public ownership, Version, finite-value, and graph-state checks remain in their original functions.

## Actual reference and baseline

The frozen V21 image `37354bc1e987780547c92b1375e9992e3415e3c4875da399c507b8ca5ae54f6a` rejected all 14 new cases with status 2. All 14 cleanup and byte-replay checks passed. The complete original report and traces are retained in `build/v22-baseline14-v21`.

The reference was actually executed on the original AI395 Torch 2.15.0+cpu installation, Git revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, reporting AVX512 CPU capability and one Torch thread. Selected Torch module and extension bytes and nine filesystem identity fields were verified before and after execution. This does not claim a complete installation audit.

The 14-case reference is 772651 bytes, SHA-256 `c8478bd1d594e4af0c06885b8796cd97568eceb858f18b7f7453fbd01177d63e`. It records seven geometries at ranks 5 and 64, three backwards per case, gradient reset before the third backward, stable leaf identity, fresh retained gradients, unchanged held gradient aliases, and unchanged forward and seed objects.

| Tail shape | Target strides | Seed strides | Coverage |
|---|---|---|---|
| [2,2,64] | [2,1,0] | [256,128,2] | Three active axes with physically coalescible outer axes |
| [2,31,3] | [3,0,1] | [256,8,2] | Scalar outer group of 3 separated by a storage gap |
| [2,10,12] | [12,0,1] | [256,16,1] | Contiguous outer group of 12; no false 16-column group |
| [2,2,4,4,4] | [2,1,0,0,0] | [256,128,32,8,2] | Five active axes and three successive zero-stride reductions |
| [2,2,3] | [6,3,1] | [24,12,2] | No expanded target axis |
| [2,2,3] | [3,0,1] | [0,6,2] | Overlapping external seed |
| [2,1,31,3] | [3,99,0,1] | [256,511,8,2] | Arbitrary singleton stride between noncoalescible axes |

All seed views start at one F64 word. Tracked targets retain the existing 256-element bound. Prefix singleton axes lift each geometry to the two tested ranks.

For [2,2,64], actual Torch produces four first leaf words `e0b2f80f6de13240`. Gathering the seed before backward produces `e1b2f80f6de13240`, one ULP different in every word. The seed storage bytes are the original non-dyadic 4-by-64 gap fixture, unchanged.

For [2,2,4,4,4], actual Torch produces `e1b2f80f6de13240` after three separate descending-axis reductions. That case has its own actually executed reference. The three-axis expected words are never copied into it.

## Group calculation

A bound-only change is insufficient. With two active axes, at most one active axis remains after selecting a reduction, so the full output count equals the reduction kernel's outer-group count. More axes can introduce physical gaps between outer groups. Treating all outputs as one group changes the scalar four-column or contiguous sixteen-column cascade decisions and can change rounding.

The existing single-axis sum creates a contiguous result. TensorIterator uses that defined output's strides to order the remaining active dimensions from right to left. The helper therefore starts at the rightmost non-reduced active dimension, skips singleton dimensions and the selected reduced axis, and merges the next active dimension only when its seed byte stride equals the current group count times the fastest byte stride. It stops at the first gap.

Two zero strides can merge because both sides are zero. A zero and a nonzero stride cannot merge. An empty collection of non-reduced active axes uses group count one.

Each output still gets its original first input address from `u1524_rankn_fill_address`. The sum helper receives that per-output address, the physical group count, and the output index modulo that group count. The modulo index selects the existing summation order; no group-relative offset is subtracted from the actual address.

The first reduction reads the original seed. Later reductions use the already contiguous scratch result through unchanged code. With no expanded target axis, the original logical gather is used. No floating-point arithmetic helper, typed load/store, capture, accumulation, release, or Saved Version function changed.

The unchanged caller selects a reduction only when its extent exceeds one. If output count is zero, the element loop is never entered. For a positive count, the logical inner product is positive. These existing conditions and the explicit group-count-one fallback avoid zero divisors.

Primary sources at the actual Torch build revision:

- [Output-prioritized dimension ordering](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp#L226).
- [Adjacent-dimension coalescing](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp#L602).
- [Scalar and vector reduction groups](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/SumKernel.cpp#L491).
- [Descending expanded-axis reductions in as_strided backward](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/FunctionsManual.cpp#L3470).

## Explicit domain transition

The original `seed_controls.py` is unchanged. Its six cases genuinely produce four passes and two historical-domain failures on V22: the two three-axis operations now succeed where that driver expected status 2. All six lifecycle and replay checks still pass; all four original NaN and storage-gap safety cases retain their original assertions.

`transition.py` runs that original driver and requires exactly this preserved outcome, including its exit code 2 and the two precise unexpected-success exceptions. It then verifies the same two original input geometries against a separate actual-Torch reference. The geometry is extracted from the fixed original function prefix. The NaN-filled storage gaps, existing accumulated gradients, released seed parent, held retained aliases, and subsequent ones-seed retry are preserved.

The positive two-case reference is 34855 bytes, SHA-256 `0dcbd2ab8dbd2f2b7afee884ce21f2faa509b13681361f39321e2ad7712fa4ed`. The combined result is explicitly named `PASS_DOMAIN_TRANSITION`; it never relabels the original six-case result as six unchanged passes.

## Reproduction and source identity

Apply the static package to the complete frozen V21 source tree:

```text
python3 -I -S -B apply.py --basis /absolute/source-v21 --output /absolute/new-source-v22
```

Use `--reverse` with the resulting tree to restore all 46 original source/tool files. The complete actual forward/reverse proof is `build/v22-seed-axes-roundtrip-resume1.json`. It also preserves the explicit historical-unknown retirement receipt from the interrupted first packaging launch.

The source runtime is 13105801 bytes, SHA-256 `edc94e4bca19b576e765427a0ab001d0c2c08cdf21893779c9336b3273d19424`; the manifest is 7983 bytes, SHA-256 `2d83187954a061746ce1672283d491fcf704cfa57b1e63b0359f62f9d451d534`.

There remain 3964 functions, 42 units, and 32068 external calls, leaving 700 call slots. This change adds 14 instructions and no call sites. All original resource limits remain fixed.

The complete cold image is `62068229238768f420f3b1187e7a609fab9a8810a7ce68f836852375d9b93a53`. The new 14-case suite, original 32-case suite and eight-case audit, independent 16, original reduction six, self-multiply 16, and versioned domain transition passed on this same image. The original six-case domain-refusal report is retained separately with its explicit two changed-domain outcomes. Additional cumulative entry and compatibility results belong to their own published qualification records.
