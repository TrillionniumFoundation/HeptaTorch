# Explicit Intel L9 F64 sqrt profile

This independent candidate retains the complete shared VML2475 parent and
adds 30 integer HIA functions. It changes only the word-kernel target inside
`native_f64_sqrt`. All old AMD EXHA functions, the integer correctly-rounded
sqrt helper, tensor construction, strided traversal, errors, Owner behavior,
autograd refusal and every unrelated operation remain byte-identical.

The candidate selects an explicit Intel L9 evaluation profile. It does not
detect the host CPU or transfer the older AMD EPYC profile's qualification.
The parent source is pinned by its complete SHA256 in `emit.py`; removing
the 30 appended functions and reversing the single call target recovers
every byte of that parent.

## Numeric construction

Ordinary positive finite inputs use an approximate reciprocal-square-root
seed followed by a four-coefficient correction polynomial. Residual and
Horner evaluations use the inherited integer software FMA; the final
product and correction are fused. Tiny and very large positive inputs use
the inherited exact integer 512-bin seed recipe, three fused Newton
refinements and a split-square residual correction. Zeros, negatives,
infinities and NaNs retain the parent's special-value envelope.

The 8192 binary32 seeds are primitive results, not binary64 sqrt answers.
The original two probe sources independently measured every one of the
16,777,216 positive binary32 encodings in [1,4), once with the scalar
instruction and once with the packed instruction. Every 2048-word bucket
was constant, and both probes agreed completely. The measured Intel table
differs from the old AMD table. The original table generator is retained
verbatim and its generated HIA has a complete namespace inverse.

The 512 rare-case seeds are calculated in HIA with integer midpoint and
ties-to-even arithmetic. A separate complete comparison against all 512
fixed-library entries passed; no table of binary64 sqrt outputs is used.

All runtime arithmetic and lookup control flow are native HIA. The C probe
programs and Python generator are build provenance only. Runtime calls no
host numerical library, uses no floating-point hardware instruction and
introduces no allocator or syscall dependency.

## Build and qualification boundary

`build.py` reversibly derives the previously qualified paired builder,
preserving its complete process helpers, all stream checks, two independent
cold compilations and exact product comparisons. `compose.py` checks every
new block, SSA use, callee, source input and complete parent inverse. The
original native partition parser must accept the complete aggregate.

A successful build is **BUILD_ONLY**. It does not imply the candidate passes
the actual fixed Torch oracle. The older Intel observation on the AMD
parent remains a numerical FAIL. The separate successor gate must replay
the entire original 51-case, 236,978-element population with unchanged
finite 0-ULP, signed-zero/infinity and NaN predicates, and retain every raw
request, response, Owner observation and independent replay result.

Example:

```sh
python3 -I -S -B tools/current_runtime/f64_sqrt_l9_v1/build.py \
  --parent EXACT_SHARED2475_RUNTIME \
  --compiler FIXED_COMPILER --linker-image16 FIXED_IMAGE16_LINKER \
  --output FRESH_PAIRED_DIRECTORY
```
