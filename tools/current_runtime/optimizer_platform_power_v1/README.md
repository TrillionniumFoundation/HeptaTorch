# HIA platform-compatible binary64 beta power

This component implements the scalar beta power used by the locked x86/FMA PyTorch reference. The HIA runtime consists of 28 functions and uses integer-backed binary64 add, subtract, multiply and fused multiply-add. It has no C, Python, libm, or Torch runtime call.

The algorithm and exact hexadecimal tables come from Arm optimized-routines v23.01, commit `56e3bf05c19c4e28e1f5edd9093c712f16c5c32a`, under its MIT option. The unchanged upstream source and complete license notices are included. Five balanced table lookups and four numerical helpers add nine core HIA functions. The selected thirteen existing arithmetic/buffer dependencies are whole functions from the published 3802-function runtime; `source/provenance.json` records every identity.

## Actual result

Both original-bound native builds produced the same seven complete products, including the 163840-byte executable with SHA-256 `0a3eb416dbfff5923261bded1e58eff6bb783eb063bd1207537a10030b15c085`. The longest stack path is 18016 bytes. The original 60-second compiler/linker deadlines, 1 MiB object limit, 8 MiB link request/image limits, and stack bound were unchanged.

All 5663 valid cases match the previously frozen `platform_pow_word` values exactly. All 50 invalid inputs and all 11 malformed requests are rejected. The complete 36-frame request/response stream, every per-case result, both build reports and all original inputs/products are retained. A separate portable reproduction regenerated the exact same source from the selected complete dependencies and rebuilt and reran it.

The pre-existing 192-bit power enclosure remains unchanged. Its correctly rounded result differs from the fixed platform pow result on four recorded inputs. This component reproduces the platform operation sequence for optimizer compatibility; `evidence/four-platform-differences.json` retains the mathematical and platform words. Those four differences are not hidden or relabeled as changes to the mathematical oracle.

## Domain and wire format

Inputs are finite `0 <= beta <= 1` and unsigned integer exponents up to `2**32 - 1`. Signed beta zero is accepted and canonicalized to positive zero when the exponent is positive, exactly as in the existing optimizer beta-power contract. Exponent zero returns one. Domain errors return status 2. The power scratch buffer requires at least 16 bytes. This is a specialized optimizer component.

The public request is `HTPWCF01`, version 1, count, total byte length, then `(beta_binary64_word, exponent)` pairs, all little endian 64-bit words. Counts are limited to 4096. Responses use `HTPWCR01`, version 1, status, count, total length, then `(beta_word, exponent, status, result_word)`. The unchanged Owner packet envelope carries each frame. Malformed frames return status 100 and no records; an empty valid request returns an empty success.

## Reproduction

Run Python with `-I -S -B`:

```sh
python3 -I -S -B reproduce.py --compiler /absolute/stack-module-compiler --linker /absolute/stack-linker-session --oracle /absolute/full-qualification.json --output /fresh/absolute/output
```

The compiler and linker are checked by the unchanged frozen build driver. The oracle is the complete `tools/current_runtime/optimizer_binary64_power192_v1/evidence/full-qualification.json`, 2656829 bytes, SHA-256 `9f17d8833226d76de99bec24b42f9b45885148db5719d38f5d37872fc468555d`. No reference values are recomputed or substituted. The qualification takes all 5713 cases from the original frozen generator and verifies each valid index, beta and exponent against that whole archived oracle before executing HIA.

`diagnostics/` retains the host operation model and the original prototype. These are construction diagnostics; reproduction and HIA execution use neither the host model nor the compiled C prototype. The generator parses the checked hexadecimal constants without loading libm.

This package establishes the standalone numeric component. Separate integration evidence qualifies optimizer behavior. The original14, original35 and whole-PyTorch completion gates remain open.
