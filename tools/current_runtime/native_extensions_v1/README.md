# Native scalar conversion, fill and flip integration

This integration compiles the fixed scalar1893 HIA source plus two additive
extensions into one static x86-64 ELF: opcode 204 implements tagged scalar
conversion and strided in-place fill; opcode 205 implements rank-N tensor flip.
The image contains 1,907 HIA functions in 35 compilation units. Every object is
compiled from source. The production execution path does not import Python,
Torch, NumPy or a host numerical library.

The build-only status is deliberately separate from runtime qualification.
Neither a source inverse nor an inherited test result grants acceptance to a
new executable. Existing default-runtime selection and whole-PyTorch declaration,
derivative and subsystem completion counters are unchanged.

## Implementation scope

| Extension | Added behavior | Explicit remaining limits |
| --- | --- | --- |
| [Tagged scalar conversion and fill](../scalar_float_fill_v1/README.md) | Original Bool, Int64 and binary64 scalar inputs converted in HIA to F32, Bool, I64, F64, Half or BFloat16; strided fill, validation, versioning and transactional rollback | No new differentiable-view history or backward execution; original Half/BFloat16 differentiable-view cases 36–39 remain on hold |
| [Rank-N flip](../rankn_flip_v1/README.md) | Rank 0–64, explicit dimension lists, six dtypes, supported retained views, independent output storage and preserve-format layout | No autograd or accelerator support; noncanonical logical Bool bytes are explicitly refused |

The scalar path implements actual fixed-reference distinctions between empty,
singleton and multi-element destinations. In particular, Int64-to-F32 rounding
and singleton reduced-float conversion have different intermediate types.
Scalar Half NaNs are canonicalized to the fixed CPU fill behavior while
preserving their sign. These distinctions have dedicated boundary inputs.

## Cold build

The complete parent source SHA256 must be
`46e8c8a0ae3169ee181ce7ee6c26c910e11e1f8f91af94076efa47c80b76c360`.
The compiler and linker are the individually pinned native tools used by the
scalar1893 builder.

```sh
python3 -I -S -B tools/current_runtime/native_extensions_v1/build.py \
  --parent /absolute/path/to/scalar1893/runtime.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new-cold-build
```

The builder records every extension source, the complete baseline, composition
inverses, compiler processes, object files, native linker inputs and the final
ELF. It rechecks source identities after compilation and never reuses parent
objects. `candidate.json` reports `PASS_NATIVE_BUILD_ONLY`, not numerical
acceptance. Repeat this command with a distinct fresh output directory for an
independent cold build.

## Actual reference and native qualification

[`tests/native_extensions_v1/collect.py`](../../../tests/native_extensions_v1/collect.py)
uses the existing pinned complete-private-installation custodian and original
process supervisor. It verifies every private interpreter, support and official
Torch wheel member before and after running the scalar and flip collectors. The
fixed official reference is CPU Torch 2.15.0 with AVX2 and one thread. Reference
collection executes no HIA image.

```sh
python3 -I -S -B tests/native_extensions_v1/collect.py \
  --prefix /absolute/path/to/private-reference \
  --copied-manifest /absolute/path/to/private-copy-manifest.json \
  --output /absolute/path/to/new-reference-evidence
```

The [scalar qualification](../../../tests/scalar_float_fill_v1/README.md)
contains 8,460 actual-reference cases, including 630 layout cases, plus protocol,
strict-leaf, no-grad and late-error rollback controls. It retains raw wire
traffic and reads the complete Owner during execution. It logs Owner lengths
and hashes; it does not claim a retained complete Owner archive or offline Owner
replay.

The [flip qualification](../../../tests/rankn_flip_v1/README.md) contains 942
actual-reference cases, refusal and rollback controls, and actual allocation
failure followed by recovery in the same child. It retains complete raw Owner
observations and supports an independent wire/physical replay of every frame.

[`inherited_decimal.py`](../../../tests/native_extensions_v1/inherited_decimal.py)
also re-executes the unchanged original scalar203 decimal corpus and controls
on the selected new ELF. The original producer is SHA-pinned, its test functions
are extracted without editing, and all raw frames and complete Owner
observations are independently replayed. This checks the inherited parser
subset; it does not stand in for the original full 44-case fill gate or all
earlier subsystem populations.

Run-specific acceptance belongs in the retained reports with the exact native
SHA256 and raw evidence. A finite operator result is not a complete PyTorch
contract or a full HIA rewrite claim.
