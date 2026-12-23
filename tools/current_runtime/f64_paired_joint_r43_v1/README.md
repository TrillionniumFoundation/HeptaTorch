# HIA paired F64 multiplication and public gradient references

This increment completes the frozen 16-case high-rank multiplication population: the previous sibling/layout image passes six self-multiply cases, while this image passes **16/16**, including independent operands and differently strided aliases of one leaf. The original PyTorch observations are unchanged. Both the original thirteen-module client and the repaired live fourteen-module client match every observed field, including two backward rounds, retained gradients, held wrappers, output/gradient layout, storage relationships and version counters.

## Native implementation

Three HIA functions implement paired forward computation, backward computation and paired gradient propagation. Four existing functions select and validate the new path. Four complete functions move to the new unit to keep the original compiler and linker limits intact. Self-multiplication continues through the already qualified self path.

For independent operands, backward forms the two contributions `g * right` and `g * left`. When view chains meet at one parent, propagation combines both contributions in a fresh owned gradient buffer before updating that parent. This preserves the first gradient's version and prevents scratch-buffer mutations from appearing as extra user-visible gradient updates. Existing retained capture, SavedVersion, graph release and ownership paths remain active.

The source includes the nine-function F64 semantic repair and the sibling-view admission repair. It has **3,968 functions in 43 units**, **183,764 instructions**, and **32,179 external calls**, leaving **589** under the unchanged 32,768-call limit. All fourteen original toolchain limits remain enforced. The combined producer checks complete runtime and unit inverses, existing signatures, function order, exact whole-function moves, valid dependencies and unchanged accepted inputs.

## Live client corrections

Only `_tensor.py` and `_native.py` change:

- Tracked high-rank F32/F64 `as_strided` selects the existing native tracked-view command.
- Binary results preserve the operands' rank-N transport designation.
- Inspection query modes 2, 4, 5 and 6 use the established inspection frame family.
- A repeated `.grad` lookup balances the additional native public reference when the Python wrapper is already cached. The first wrapper retains its owned reference; the cached wrapper stays usable.

The last correction fixes an actual reference leak. Correcting only inspection routing exposes still-live released handles; balancing the acquired reference makes the unchanged stale-handle checks pass. Four negative controls reverse only that balance operation and reproduce the leak while retaining correct inspection routing.

## Same-image qualification

Every success below uses native image `b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c`.

| Population | Result | Oracle or checked contract |
| --- | ---: | --- |
| Original frozen multiplication layout, original client | 16/16 | Complete original actual-PyTorch observations; zero field differences. |
| Frozen multiplication layout, live client | 16/16 | Same observer/reference/predicates; only the separate controller's client-count admission changes from 13 to 14. |
| Paired no-grad and error controls, original client | 40/40 | Sixteen no-grad cases and 24 SavedVersion/freed-graph cases; full lifetime and replay. |
| Same controls, live client | 40/40 | Same predicates; both prior 24/40 outcomes remain preserved. |
| Existing high-rank no-grad self-multiply | 20/20 | Exact dyadic values, modes, ownership and wire replay. |
| Existing retained-gradient state | 16/16 | Binding/query state, lifetime and wire replay. |
| Frozen backward-error comparison | 16/16 | Original actual-PyTorch observations and 32 genuine errors. |
| Low-rank F64 arithmetic | 100/100 | Exact rational values and first derivatives. |
| Complete low-rank wire replay | 100 sessions / 7,010 frames | Byte-identical requests and responses. |
| Refusal and atomic rollback controls | 12/12 | Exact native statuses, surviving state and allocation behavior. |
| Live tracked-view/sibling population | 32/32 | F32/F64, ranks 5/64, layout, modes, sibling release and SavedVersion. |
| Public gradient reference lifetime | 14/14 | F32/F64 at ranks 0/1/2/3/4/5/64; 32 cached reads per case, release/re-publication and exact stale status 1. |
| Existing gradient-mode and arithmetic diagnostic suites | 34/34 and 3/3 | Original expectations. |
| Updated gradient-assignment suite | 38/38 | One corrected release-acknowledgment mock and three focused ownership tests. |

The original assignment suite's single obsolete mock failure is retained. Its mock returned a gradient-handle response for every command, including the newly required reference release. The corrected test supplies and checks the exact release acknowledgment, command order and retained wrapper identity. No numerical, lifetime or native error expectation is weakened.

Semantic cases and wire replays are listed separately. Frozen actual-PyTorch observations provide cross-engine comparisons; rational/invariant populations provide their stated mathematical and lifecycle checks. No new Torch capture is claimed by these executions.

An additional boundary probe passes four rank-5/rank-64 cases with two eight-level view chains, repeated backward and complete public-handle revocation. The constructor's existing ninth-view refusal is preserved. Arbitrary graph/view depth remains outside this implementation.

## Reproduce the exact source and native image

Restore the pinned R42 source through the [R42 no-grad entry](../rankn_selfmul_nograd_r42_v1/README.md). The original fourteen-module client can be restored from `inputs/live-client` in the [first R43 observation archive](../f64_semantics_joint_r43_v1/evidence/observations.tar.xz). Use absolute paths and an absent output directory disjoint from all inputs:

```sh
python3 -I -S -B tools/current_runtime/f64_paired_joint_r43_v1/reproduce.py \
  --repo "$PWD" --basis "$HT_R42_SOURCE" \
  --sibling "$PWD/tools/current_runtime/f64_paired_joint_r43_v1/sibling" \
  --pair "$PWD/tools/current_runtime/f64_paired_joint_r43_v1/pair" \
  --compiler "$HT_COMPILER" --linker "$HT_LINKER" \
  --client "$HT_R43_ORIGINAL_CLIENT" --output "$HT_R43_PAIRED"
```

The entry performs 43 fresh compilations and one link. It independently reproduces the exact native image and derives the final fourteen-module client with complete byte inverses. It records source/build qualification separately from numerical execution. The internal exploratory sibling/pair producers are not used by this public entry.

| Product | SHA-256 |
| --- | --- |
| Runtime | `0e8b4039224e1e887e9ddeb027fedb8d6f65ef5e0d0244f2ed6b15aedc09f644` |
| Manifest | `aa3c3d64bbb39dbe742b55323d94211b83c7799da853f4ce09f863d1fc97d8b8` |
| Native image | `b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c` |
| Final fourteen-module client index | `94f42402fa8b9d033575542d5573daf953ec83029817e83dc5ca0a12c5f84c0d` |

The [test instructions](../../../tests/f64_paired_r43_v1/README.md) give the independent semantic/lifecycle commands. [QUALIFICATION.json](QUALIFICATION.json) binds all reported populations and compressed raw records. Older `9eed...` native records remain historical and are not used to qualify this image.

## Remaining admission work

This paired path currently accepts the checked nonempty F64 domain with both parents tracked, matching shapes, ranks 5 through 64 and at most 256 elements. Both-untracked and mixed-tracking operands still return status 7 and are a concrete follow-up. General broadcasting, arbitrary graph depth and full upstream dtype/layout coverage also remain open.

The canonical default still has 800 functions in 15 units. Default promotion requires a reviewed successor admission profile, fresh original **35 groups / 16,365 cases**, Generator131 probes, and the additional **1,124-case / 1,175-session public-F64-view gate**, with the original provenance, numerical, ownership and stream predicates retained. The [promotion audit](evidence/promotion-audit.json) records that gap. The full-acceptance ledger remains HOLD: eleven gates in progress and six open.
