# Signed I64 Tensor/Tensor power: independent source and build candidate

This package adds integer power and its Python bindings to the fixed `operator-inputs-gc-775ed` source. It creates the separate profile `operator-inputs-gc-i64-tensor-power-v1`. The old profile, default current800 runtime, F64 leaf successor, existing workflows and historical results remain unchanged.

## Supported candidate interface

| Interface | Scope |
| --- | --- |
| `left.pow(exponent)` | Two native Tensor operands, both untracked signed int64 |
| `ht.pow(left, exponent)` | The same Tensor/Tensor scope |
| `left ** exponent` | The same Tensor/Tensor scope |
| Broadcasting and layout | Existing opcode150/default Tensor path and complete fill/layout functions |
| Not added | Scalar/Tensor, Tensor/Scalar, dtype promotion, float/complex power, out, in-place power or autograd |

The frozen upstream is PyTorch commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Complete copies of `native_functions.yaml`, `Pow.cpp`, `Pow.h` and CPU `PowKernel.cpp` are retained. The selected declaration is `pow.Tensor_Tensor`, whose integral CPU implementation calls `native::powi`. Tensor/Scalar has a separate negative-exponent rejection; this package does not expose or borrow that overload.

For a negative exponent, base1 returns1, base-1 returns the parity-dependent signed unit, and every other base returns0. The candidate reads the original exponent's low bit without negating it, including INT64_MIN. Nonnegative exponents use at most63 square-and-multiply iterations with the existing wrapping 64-bit multiplication semantics. Thus 0**0 is1; integer overflow keeps the low64 bits.

## Exact source change

Only `rankn_i64_binary_combine` in unit08 and `rankn_i64_default_command` in unit13 change. Action8 selects power. The complete original action1–7 body remains byte-for-byte intact; the command's upper action bound changes from7 to8. The old fill function still restricts division-zero handling to actions4–6.

The aggregate is `36fe59216779bb70e2650e021ea97acd44a3275f`, 14698982 bytes, SHA-256 `938d6534abb841c80d415d0ed0d9bcacdb4d95974f5e94764a8678f23a36da04`. Actual full-source counts are 4,230 functions, 43,460 blocks and 199,784 instructions. All 4,228 other runtime functions and every ordered call site remain unchanged.

Unit08 has255 signatures, 1,130 blocks and5,385 instructions. Unit13 has152 signatures,676 blocks and3,165 instructions. The original14 builder limits are unchanged. The original45 object expectations remain future build requirements: units08 and13 were already excluded from that list. External call sites remain22,463.

The complete71-file source mapping changes four paths: aggregate, two units and manifest. The14-client mapping changes only `_tensor.py`, `_functional_binary.py` and `__init__.py`. Every existing client method reverses exactly to the original9bf/775ed source. Complete old/new function bodies, whole-unit identities, client literals and upstream pins are in `complete-source-delta.json`.

## Executable build and stopped read

Use a checkout containing all87 fixed inputs from `profile-v1/input.json`, plus the original68-file retained checkout at commit `fbacd3681ba12533e41ee1aba2cfc664490a526b`. Run from the repository directory on Linux x86-64. Output must be fresh and outside both checkouts.

```sh
python3.12 -I -S -B continuation/i64_tensor_power_v1/profile-v1/build.py \
  --mode build --profile operator-inputs-gc-i64-tensor-power-v1 \
  --repository /absolute/repository \
  --input /absolute/repository/continuation/i64_tensor_power_v1/profile-v1/input.json \
  --input-sha256 70a710e49b9ccb8e9fc7cc06cd875c28c899e3a04df68047519e057f2cbda546 \
  --retained-root /absolute/retained-checkout \
  --output /absolute/fresh-power-profile
```

For a stopped readback, use `--mode read` with the same repository/input/hash/profile/output and omit `--retained-root`. The library API is `read_profile(repository, input_path, input_sha256, profile_root, *, profile=...)`. Its stable JSON result includes the validated binary and complete14-client mapping.

The executable path performs original recovery, exact775ed derivation, the power source/client transform, complete SOURCE controls, two fresh53-unit-plus-link builds, stopped process/product readback and full pair equality. Original budgets remain2040 seconds for the recovery parent,600 for SOURCE,330 per cold build,120 per tool and64MiB per complete report. The two builds must each satisfy45 original object identities and22,463 physical relocations. All108 tool processes and114 product instances are read; all57 product pairs must match byte-for-byte.

## Checks and qualification boundary

The SOURCE entry keeps the original81-value,45,927-action1–7 scalar comparisons. It records the complete original50/183 recipe population unchanged and labels that population as not executed natively here. New ordinary checks cover437 power scalar values,8 normal command actions,8 normal fill examples and9 public-client routes.

The original complete divrem parser is retained. The new kernel's local SOURCE evaluator changes only its block-transition cap from16 to256; the largest positive exponent in the finite value population takes131 transitions. No production runtime limit changes. Support-unit private names are kept separate from the core function map, while the unchanged builder continues to validate all53 units.

The hosted replay completed69,360 predicates over91 whole immutable inputs totaling20,609,589 bytes. It reconstructs all21 original aggregate parts, the complete6fa→71ece→acb9→775ed→power chain, and all reverse transforms. It checks every function ABI, unchanged body, complete unit/manifest/client derivation, and ordinary scalar SOURCE values. This is JavaScript SOURCE verification, not CPython, Torch, HIA compilation or native execution. The production binder compiles all35 fixed Python dependencies before continuing.

No numerical or full-PyTorch qualification transfers to this candidate. The exact31a CPU oracle has not yet produced a qualified installed environment; a wheel from another commit must not substitute. New native value, metadata and Owner observations remain pending. Unrelated F64 leaf behavior and the experimental parent GC/reset/statistics differences remain separate limitations. Existing28/46,35/48,168 and other functional populations are not relabelled as executed on this image.

`review-entry.js` exposes `runI64TensorPowerReview(IO,H)`. It reads the full fixed closure and parts itself, then requires byte equality with `complete-hosted-finding.json`; it does not rely on an agent-local aggregate cache.
