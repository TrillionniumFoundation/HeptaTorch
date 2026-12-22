# F64 scalar-broadcast VJP: reproducible HIA correction

This entry applies one complete function replacement and adds five HIA functions to the frozen 3,847-function joint runtime. The resulting 3,852-function image corrects bounded float64 scalar-broadcast gradient reductions used by the public L1 loss composition. It also corrects the distinction between an identical shape and an equal element count when deciding whether a binary VJP needs `sum_to`.

The default 800-function runtime is unchanged. This explicit image has bounded numerical qualification; it does not complete the full PyTorch rewrite or promote the global acceptance ledger.

## Rebuild from the published frozen packet

From a repository checkout containing the original packet parts:

```sh
python3 -I -S -B tools/current_runtime/f64_scalar_broadcast_vjp_v1/build.py \
  --output /tmp/heptatorch-f64-scalar-broadcast-build
```

The output directory must be new. To reuse the original verified archive instead of concatenating its base64 parts:

```sh
python3 -I -S -B tools/current_runtime/f64_scalar_broadcast_vjp_v1/build.py \
  --archive /absolute/path/scientific-atoms.tar.xz \
  --output /tmp/heptatorch-f64-scalar-broadcast-build
```

`--packet` selects another copy of the original packet, and `--materializer` selects the published `joint3892_developer_v1/materialize.py`. The entry uses Python's standard library and the frozen native HIA compiler and linker restored by that materializer. The compiler and resulting executable require the supported Linux x86-64 environment.

The command restores the 52 selected development files, applies the exact aggregate and compilation-unit delta, and starts all 31 native compiler processes plus the linker. It checks the aggregate/unit body inverse, all 14 frozen resource limits, all 31 object hashes, the complete final ELF hash, and that the build inputs stayed unchanged. No object cache is used. The process streams, terminal records, generated HIA, manifest, objects, and executable remain under the chosen output directory.

The resulting executable is `OUTPUT/cold/heptatorch`; the complete build receipt is `OUTPUT/cold/build.json`; the entry receipt is `OUTPUT/report.json`. This command establishes reproducibility. Numerical execution is recorded separately by the frozen test suites.

## Frozen identities

| Product | Identity |
| --- | --- |
| Original aggregate HIA | `d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc` |
| Corrected aggregate HIA | `79519d09441065ea08160087a9cace1c6710243825a42c831b529b44cefde897` |
| Corrected source manifest | `48f67a4ecd6c54fa1b9c51737d6e6af5d8004e04806aadc32d49dd0a930a7b02` |
| Corrected executable, 14,458,880 bytes | `7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a` |
| Changed unit `scan3920v1_09` | `2d4b7224c1cdcf7465f4b120fec11d5b6f203f0ed56a4d7d8f30b70883e6d685` |
| Changed native object | `4d7e2c5da06d9fadc96114d9406b415a12ab9217e6bcd2948917f9a05aca9e0d` |

Only `f64binary_broadcast_vjp_v1` changes among the existing function bodies. `sum_helpers.hepta` supplies the five added functions; `ready.hepta` supplies its replacement dispatch blocks. `apply_delta.py` preserves the other 3,846 bodies and the original partition, adds the required `is_dense` import and new exports to unit 09, and makes block-local HIA names unique within each function. `old_f64binary.hepta` is the exact expected original body.

## Numerical correction

The original binary VJP accumulated broadcast contributions sequentially in logical row-major order. PyTorch's CPU sum uses a different grouping and follows the dense physical order selected by TensorIterator. Both the grouping and the layout matter under exact float64 comparison.

The corrected additive path applies when the parent has one element, the output and parent shapes differ, the contribution has 1–256 elements, and the incoming seed is nonoverlapping dense with rank at most four. Each subtraction-right contribution is negated before reduction. The reduction uses four partial accumulators, a four-double vector width, vector tails accumulated into partial zero, scalar tails added before the final lane reduction, and the original floating-point helper operations. There is no tolerance change.

The corrected multiplication path additionally requires a seed whose non-singleton axes all have zero stride. It reads the actual seed word and computes each `seed * other` contribution in the dense physical order of the other operand before reducing. The other operand must have the same element count as the output, be nonoverlapping dense, and have rank at most four. This reproduces the local contribution layout when a scalar upstream gradient is expanded over a transposed operand. It creates no temporary tensor, preserves multiplication operand order, and performs the multiplication even when the seed is zero, preserving `0 * Inf`, NaN, and signed-zero behavior. General nonconstant-seed multiplication and other unsupported layouts retain their previous path.

The direct-assignment gate now checks shape equality instead of equal element counts. For example, a parent of shape `(8,)` and an output of shape `(1, 8)` still require a reduction over the leading singleton axis. Initializing that reduction from positive zero produces the expected zero sign. A true same-shape scalar VJP retains direct signed-zero behavior.

## Why the sum width is four on an AVX512 host

The oracle is Torch `2.15.0+cpu`, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, using one thread. Its reported CPU capability is AVX512. That process-wide capability does not select the AVX512 implementation of every operator.

In the pinned source, ordinary `REGISTER_DISPATCH` supplies a null AVX512 entry; the sum kernel uses that macro, and `DispatchStub` falls back to its AVX2 implementation. `Vectorized<double>` in the AVX2 implementation contains four doubles. Accordingly, both the vector threshold and width are four. At 256 elements, the first 16-group cascade is a single complete block; its transfers only add positive zero, preserving the implemented finite-value grouping.

The primary-source chain is:

- [SumKernel.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/SumKernel.cpp)
- [DispatchStub.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/DispatchStub.h)
- [DispatchStub.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/DispatchStub.cpp)
- [vec256_double.h](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/cpu/vec/vec256/vec256_double.h)

The earlier eight-wide candidate and its failing observations were retained. A separate diagnostic applied both groupings to the already-frozen 96 reference gradients: four-wide matched 96/96, while eight-wide matched 82/96, reproducing the earlier native failure count. That diagnostic supported the correction; the final qualification uses actual execution of the newly compiled image.

## Actual validation and remaining scope

The final image passed all four unchanged exact L1 matrices: 266 main cases, 96 reduction-boundary cases, 96 scalar-shape/layout/sign cases, and 24 additional transpose/layout cases, for 482/482. Seven domain, ownership, and refusal-recovery controls passed. Every native session exited cleanly, including the post-release audit.

Independent existing-suite regression execution also passed: weighted F64 MSE 173/173 under its existing exact policy, and the 64-case F64 DAG suite under its original `1e-13` policy. Complete wire replay passed for both suites. These retain their separate policies and are not combined into a claim that all 719 cases used one comparison policy.

`validation/cold/` preserves the actual first successful final-image cold-build receipt. The source has 3,852 functions, 39,516 blocks, and 176,195 HIA instructions. Unit 09 has 157 definitions and 99 imports, reaching the existing 256-function unit limit; its 6,863 instructions remain under 8,192. Future additions to that unit need a whole-function placement change. Static external-call sites increased from 32,707 to 32,727, leaving 41 below the unchanged 32,768 linker ceiling; `validation/capacity.json` records both source inventories. The measured maximum stack path is 388,704 bytes, with 392,800 bytes required including the existing reserve. The resource limits, observers, frozen references, and comparator policies were not relaxed.

The new strict reduction path remains bounded to the cases stated above. It does not claim arbitrary shapes, arbitrary strides, unbounded reductions, every CPU dispatch profile, general higher-order AD, or full PyTorch parity. Those remain separate acceptance work.
