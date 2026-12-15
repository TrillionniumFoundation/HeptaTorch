# Conservative native contract layer for the 217/220 successor

This is the first implementation segment of a shared automatic-backward contract. It appends five native HIA functions to the exact qualified 2191 source. The existing session guard, command routing, mutating operations and release gateways retain their complete original bodies. Mixed-family execution is not enabled or qualified by this segment.

Exact parent: 6,837,493 bytes / 2,191 functions / SHA256 e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d.
Composed source: 6,846,623 bytes / 2,196 functions / SHA256 8a4cfa822916cbb6e049fbf311a92743cde8e912e6dbaaacb2914d13e82cbfc6.

## Implemented invariants

- cross217220_canonical checks the complete existing header, Half/BF16 rank 5–64, element count 2–262144 and exact canonical strides on every axis, including singleton axes. Every product is bounded before multiplication.
- cross217220_exact_storage also requires byte offset zero and exactly two storage bytes per element.
- cross217220_gradient_contract requires both complete frozen gradient validators, with the 217 scratch parameter zero, and the canonical exact-storage contract. It does not OR the validators or neutralize their fields.
- cross217220_leaf_contract separately verifies unbound and bound leaf states. Bound leaves retain both original binding checks, exact gradient UID/shape/references, independent leaf/gradient Storage and Version, and the common gradient contract.
- cross217220_existing_view_contract distinguishes structurally accepted existing tagged-220 chains from structurally accepted untagged-217 chains through the full original chain validators. A nonzero malformed Hold cannot fall through to the untagged branch. This returns a compatible existing contract, not proof of which constructor historically created an untagged node, and is not a mixed-chain validator.

The admitted canonical gradient intersection excludes empty gradients, element-count-one scalar special cases, noncanonical singleton strides, scratch gradients and retained-role fields 416/424/432. Ordinary gradient publication need not set those retained-role fields; it is not rejected merely because a public token exists.

## Concrete integration blockers retained

The current Owner control word at 4088 chooses a session family. It cannot safely be deleted while validators, gradient bindings and teardown still depend on that choice.

Existing 220 op44 nodes own a 64-byte Hold at 272: magic 5208766201260552753, schema 1, node/UID, actual parent/UID, chain depth and ultimate leaf. Existing 217 views require 272 to be zero. Empty 272 is not constructor provenance. New mixed constructors require an explicit, separately specified owned tag and complete per-node checks; an unknown or malformed tag must be rejected.

Both leaf implementations use gradient node/UID/flag at 384/392/360 and gradient references at 400 with node references at 208. Their full accepted gradient roles differ. The exact intersection above is a starting contract, not proof that every existing lifecycle or numeric path is interchangeable.

The initial mixed numeric scope should use canonical positive contiguous rank 5–64 Half/BF16 chains, element count greater than one and depth at most eight. It must cover actual shared leaves and mixed parent edges; merely coexisting independent graphs does not close this blocker. The exact IEEE, accumulation order and Version sequence need actual reference comparison, especially NaN priority, signed zero, overflow, repeated accumulation, clear and republish.

Teardown must preserve each actual parent edge until the current Tensor and geometry have been validated and released. The corrected 220 path releases the Tensor first, then both original op44 parent slots, Saved objects and four Holds. One common release contract must retain all reference, UID, queue and rollback guards. Calling both old destructors or accepting either validator is insufficient.

## Reproduction and qualification boundary

Run:

    python3.12 -I -S -B tools/current_runtime/cross_family_contract_v1/compose.py \
      --parent /path/to/exact2191/native/runtime.hepta \
      --output /new/independent/source-output

The composer checks every call's declared arity and types, all SSA definitions and block-local operands, complete branch arities/types, the entire 2,191-function inventory and a whole-source byte inverse. All original session and release functions remain exact.

Actual composition job 1a279975b7f-10ced-1d591 ended succeeded/exit0 with complete durable streams. The first composition attempt 1a279952248-10ced-1d571 failed because the author's initial signature regex greedily captured effects/entry parentheses as part of the return type. Its complete source, process receipt and error are retained. The corrected regex terminates each signature capture at its closing parenthesis; HIA bytes were unchanged. Native compilation, native runtime tests and cross-family qualification remain unperformed for this segment.

The independent prior lifecycle audit is preserved at commit 0557bc2d7ff5b760b7b1825bbea0a3a1995ea397 under reports/cross_family_lifecycle_audit_v1/.
