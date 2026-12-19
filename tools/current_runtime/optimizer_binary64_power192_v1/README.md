# Native integer power enclosures for binary64 optimizer coefficients

This component implements `beta ** step` directly in HIA using unsigned integer arithmetic. Its input domain is finite `0 <= beta <= 1` (including signed zero), with an unsigned exponent from zero through `2**32 - 1`. That exponent ceiling matches the current Adam step decoder. The executable links no host floating-point library and runs through the ordinary native `HTOWNR01` / `HTOWNS01` session framing.

## Actual qualification

The generated source contains 12 functions and 1,054 instructions, occupying 43,251 bytes, SHA-256 `d418862f789d745815f12eeb6ead197ce6bc038c6679a973e2856b0cf8a75792`. Both independent builds produced the same 45,056-byte executable, SHA-256 `1a0cc1eeb0e3ef0c02a812e2826256c9f45345477ab6e3f42fc0fb8667e39153`; all seven complete source/object/link-request/output products matched. The original source grammar and SSA checks passed, with highest slot 417. Native maximum stack path is 17,216 bytes under the original limit.

The actual public test stream has 5,713 frozen numeric cases: 5,663 valid inputs returned matching outward bounds and the expected binary64 word, and 50 invalid inputs returned the defined domain error. There were no ambiguous cases in this matrix. It includes 1,679 correctly rounded zero results, boundary powers at and around the smallest subnormal, betas immediately below one, ordinary Adam beta values, and the maximum accepted exponent. Eleven malformed frames were rejected, followed by successful valid requests in the same process. The complete 93,095 request bytes and 641,984 response bytes are retained.

The independent reference uses exact rational powers for 2,658 cases and 256-digit directed powers from Python's `_pydecimal` implementation for 3,005 cases. The Python documentation distinguishes its correctly rounded implementation from the C decimal implementation's weaker guarantee; the final qualifier explicitly imports `_pydecimal`. The earlier C-decimal run and whole-source oracle upgrade remain in the evidence. See the [official decimal power documentation](https://docs.python.org/3/library/decimal.html#decimal.Context.power).

Four cases differ by one binary64 representable step from this machine's Python float `**` result. The full records remain in the report, and both exact rational and Python-decimal references select the HIA result. This is a mathematical power component; equivalence to every platform's PyTorch scalar-power behavior remains a separate compatibility decision.

## Arithmetic and enclosure argument

A nonzero endpoint is represented as `(M, E)` with a 192-bit unsigned integer significand satisfying `2**191 <= M < 2**192`. Its exact value is `M * 2**(E - 4096 - 191)`. Zero has a zero significand. Every binary64 input embeds exactly: its 53-bit normalized significand is shifted left by 139 places. Subnormal inputs are normalized with integer shifts before this embedding.

Multiplication first forms the exact 384-bit product. The generated schoolbook routine uses six 32-bit limbs per input and twelve output limbs. At each inner iteration, the largest possible sum is `(2**32 - 1)**2 + 2*(2**32 - 1) = 2**64 - 1`, so the generated unsigned additions cannot lose a carry. After normalization, the lower endpoint discards the low product bits; the upper endpoint adds one precisely when any discarded bit is nonzero. A carry out of the significand renormalizes it and increments the exponent. The destination may alias either input because all source words are loaded before any result is stored.

The exponentiation loop keeps separate lower and upper endpoints for both the accumulator and the current squared base. All values are nonnegative, so lower-times-lower with downward rounding and upper-times-upper with upward rounding preserve inclusion. The initial intervals are exact. Induction over the exponent bits therefore encloses the exact integer power after every multiplication. The accepted input interval is at most one; its outward-rounded endpoints also remain at most one because one is exactly representable in this endpoint format.

If an upper endpoint is at most `2**-1075`, any remaining positive power and accumulator product is also at most that value. The routine then returns the enclosing interval `[0, 2**-1075]`. Both endpoints round to binary64 zero under nearest-even rounding, including the exact midpoint. This shortcut bounds internal exponents before any subsequent multiply and preserves inclusion of the real, possibly positive, mathematical result.

The final conversion handles normal values, subnormals, and the half-minimum-subnormal boundary separately. It examines all discarded bits and applies ties to even. Nearest-even rounding is monotone on nonnegative values. Consequently, when both outward endpoints round to the same binary64 word, every value in the enclosed interval has that same rounded result. If the endpoints round differently, status 3 reports unresolved rounding and supplies both bounds; it does not guess a result. The 192-bit precision is not presented as a proof that all possible inputs avoid this conservative status.

## Protocol

The request body is the eight-byte magic `HTPOW192`, then three little-endian u64 words: version 1, case count, and total body bytes. Each case contains two u64 words: the exact binary64 beta bits and the unsigned exponent. At most 4,096 cases are accepted per frame, and total body length must equal `32 + 16 * count`.

The response begins with `HTPW192R`, then four u64 words: version, frame status, case count, and total response bytes. Frame status 100 rejects malformed input; status 3 reports insufficient output allocation. Each 112-byte case record contains beta bits, exponent, numeric status, accepted result word, rounded lower word, rounded upper word, then four words for each endpoint (three little-endian significand limbs and the biased exponent). Numeric status 0 means the common rounded result is accepted, status 2 rejects the numeric domain, and status 3 reports different endpoint roundings. Invalid cases carry zeroed numeric outputs. Scratch storage belongs to this standalone session and is reused between calls.

## Reproduce

The complete evidence archive contains the pinned compiler and linker, original parser/stack inspector, generator, qualifier, both builds and all raw public streams. After restoring the archive, run its package:

```sh
python3 -I -S -B package/reproduce.py --output /absolute/new-power-reproduction
```

The command generates all HIA source, builds twice, compares complete products and executes the frozen numeric matrix. It uses only Python's standard library as the independent build/test host. All arithmetic in the delivered executable is HIA integer arithmetic.

## Integration status

The combined 3748-function runtime still refuses wide-option Adam/AdamW STEP before mutation. This component supplies the power prerequisite; it is not yet connected to that optimizer dispatch, group planning or moment update. The four platform float-power differences, F32 scalar conversion rules, full F64 parameter/moment comparison, and the original Owner/Storage/Version gates remain explicit integration work. No whole-PyTorch declaration, derivative or subsystem acceptance count is promoted by this component.
