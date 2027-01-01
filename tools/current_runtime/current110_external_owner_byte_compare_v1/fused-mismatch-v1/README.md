# Fused ordered-byte mismatch predicate

This isolated successor changes only `life_owner_scan` inside
`native_f32_graph_external_owner_r46_v1`. The complete original function,
complete candidate, both complete unit27 source files and every intermediate
whole-file hash of the five reversible edits are retained.

## Concrete source change

The existing active mismatch is folded into the kind mismatch accumulator.
The final branch uses one zero comparison. The candidate also removes the
idempotent initial active OR, the now-unneeded active-zero constant and the
previously unused 63325 constant. The resulting source changes are:

| Measured source quantity | Before | Candidate |
| --- | ---: | ---: |
| Complete function bytes | 18,334 | 17,980 |
| Function assignments | 173 | 168 |
| Unique function SSA declarations | 261 | 256 |
| Complete unit27 bytes | 707,503 | 707,149 |
| Complete unit27 assignments | 8,174 | 8,169 |
| Remaining assignments under original 8,192 cap | 18 | 23 |

Exactly three pure compare/merge instructions and two constant instructions
are removed. This is a source-instruction result. Machine size, native stack,
elapsed worker time and throughput have not been measured for this successor.

## Complete 128-bit condition proof

Let the eight active bytes be a0 through a7 and the eight kind bytes be k0 through
k7. The old two groups compute:

- A = (a0 XOR 1) OR a1 OR a2 OR a3 OR a4 OR a5 OR a6 OR a7.
- K = (k0 XOR 93) OR (k1 XOR 247) OR k2 OR k3 OR k4 OR k5 OR k6 OR k7.

The old branch condition is A == 0 AND K == 0. The new accumulator computes
A OR K and compares it with zero once. Bitwise OR is zero exactly when every
input bit is zero, so both conditions constrain the same 128 input bits.
The complete checker derives these constraints from the actual typed HIA
instructions. The proof records every bit constraint; it does not replace
the all-domain argument with selected normal examples.

Both address calls and all 16 byte reads retain their complete order, argument
expressions and wrapping 64-bit addresses. The active group is completely read
before the kind group. There is no new conditional edge before any read.
Every possible first-trap event prefix is preserved, including an opaque
address-call trap. The two outgoing block values and destinations are identical.

All 17 other blocks are byte-identical. The complete public signature and
effects are identical. Both complete functions pass the V8 typed SSA/CFG check,
including all edge arities, argument/result types, local definitions and unique
SSA names. This supplies a complete-function stuttering argument: each visit
to the changed scan block has the same ordered observable effects and the same
outgoing state; every other block remains exactly the original body.

## Actual V8 execution

`CHECK_FUSED_MISMATCH.js` actually returned PASS in **7.349 seconds**.
The complete 826,045-byte `PROOF.json` retains:

- The exact complete function and unit inverses.
- All 254 signatures, all 116 ordered defined-function call lists and all 128
  normalized bit constraints.
- Typed declarations before and after, the ordered 18-event projection and
  both complete outgoing states.
- 4,375 actual parsed-SSA observation comparisons: all 256 values for each of
  the 16 bytes, 256 paired-XOR mismatch cases, all 18 first-trap positions and
  five wrapping-address fixtures.
- Seven complete mutated HIA functions, their typed SSA checks, rejected
  semantic gates and complete concrete counterexamples.

The seven mutants test lost active carry, a wrong kind constant, a wrong active
constant, a dropped upper kind byte, a repeated read address, an inverted final
predicate and XOR cancellation. All seven have actual distinct observations,
rather than rejection based only on a changed file digest.

The finite evaluator runs the actual scan-block SSA with two opaque address
results and sparse byte memory. It is distinct from the full 395-function
Python VM, which was not rerun. The all128-bit normalized predicate and the
whole ordered effect projection are the general source argument.

## Original unit constraints

The complete unit still has 254 signatures, 116 definitions, 138 imports,
1,631 blocks, 1,739 call occurrences and 1,105 imported-call occurrences.
Every ordered call list is identical. All 115 other defined bodies and every
import/export declaration are byte-identical. Maximum blocks per function is
102; maximum parameter count is 16 and maximum result count is 3.

The original 14-limit table is bound to the unchanged complete 18,797-byte
builder and prior 22,392-byte profile. Applicable source limits are checked
over the complete unit. Native object, link, image and machine-stack admission
still require their real original gates.

The prior profile is an input context, not a newly generated successor profile.
This delivery does not create a new complete112 package, change production
defaults or update the registry.

## Rechecking

`INPUTS.json` supplies every exact file identity. Evaluate the frozen
`CHECK_FUSED_MISMATCH.js` function in V8 and call:

```javascript
checkFusedMismatch(
  { relation, before_unit, after_unit, builder, profile },
  pinUtf8
)
```

Each input value is the entire UTF8 file, and `pinUtf8` returns its exact
UTF8 byte count and SHA256. The returned proof is deterministic; the separately
recorded `actual_V8_elapsed_seconds` is an observation added after the call.
The initial relation's pending-check field records its creation before this
actual V8 run; `PROOF.json` and `ACTUAL_V8_TERMINAL.json` provide the completed
result.

No Python or native tool ran for this successor. No new image or runtime
qualification and no whole-worker speedup are claimed.
