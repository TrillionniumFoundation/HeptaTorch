# Process-wide warning repetition control

This package contains the finite client implementation of `set_warn_always` and `is_warn_always_enabled` and complete recorded evidence for the four existing warning sites: the shared Float/Complex requires-grad warning, scalar `T`, non-matrix `T`, and scalar `mT`.

The control is process-wide, starts at False, accepts only an exact Python bool, and is visible across threads. True bypasses each existing once state without consuming it. False uses the original shared scalar reservation state and the three distinct transpose states. The transpose state is consumed before dispatch, including a warnings-filter error. No warning is dispatched while a state lock is held. The scalar dispatcher and numerical methods remain the frozen deferred-warning-v2 parent, including its suppression-bit repair.

## Actual qualification

Eight fresh reference scenarios contain 242 observations. Eight candidate native processes and eight complete protocol/Owner replays match all 242 on the same recorded image. Eight baseline processes retain 145 differences and 97 matches. The actual original `torch.testing._internal.common_utils.TestCase.assertEqual` comparer made 484 calls at its original default tolerances. The complete original `test_tensor_with_grad_to_scalar_warning` method ran in seven scenarios, preserving all 21 assertions and the original warning context.

The API scenario covers strict bool rejection, invalid arities, extension type names and cross-thread state visibility. Other scenarios cover each once site under always/error/ignore filters; True/False transitions before and after consumption; shared Float/Complex order; body-error precedence; printed warnings; and sys.last exception identity, cause, context, traceback and suppression flags. Literal tensors are CPU F32, rank at most four.

Raw reference observations remain intact. Only four exact fixed-wheel C++ location suffixes are projected for comparison. Arbitrary text, tolerances and exception metadata are unchanged. Torch was loaded in native test controllers for the original assertion framework and provenance; a TorchDispatchMode rejected Torch product kernels during native actions.

## Reproduce the finite offline checks

From a checkout containing this directory:

```sh
python3 -I -S -B tools/current_runtime/ordinary_tensor_warn_always_control_static_r46_v1/replay_local_static.py --output /tmp/warn-always-static-replay
```

The output must not exist and must be outside the package. The CLI checks the full inventory, original T/V, both client inverses, all six original negative controls, every retained authority and evidence member, the original method/context, recorded comparisons, complete request/response frames, all eight live tables and every 84-word live descriptor in each Owner snapshot, and final descriptor-only release. It launches neither Torch nor native execution, compiler, SOURCE or cold build. Its result is an offline replay of recorded evidence.

## Evidence and history

`client/before` contains all 14 frozen clients; `client/after` contains the two changed files. The other twelve remain byte-identical. `code` preserves the transform, independent verifier, executable reference/native/comparison controllers and complete Owner implementation. `upstream` preserves fixed primary contracts, complete selected original test source and licenses. `evidence` bundles complete raw files using zlib/base64; `ARTIFACTS.json` identifies every member. Binary frame streams, Owner images and uint64 values retain their original bytes.

History retains the actual deque type-name mismatch and exact type-flags fix, the native observation-adapter failure and metadata/raw-bytes unpacking repair, prior successful parent runs, and the explicit 39-byte parent suppression repair. The first packaging attempt preserved a misplaced environment-lock classification; the first offline replay preserved a Python 3.14 AST display mismatch. The latter is repaired by explicitly retaining empty AST fields when available, recovering the exact original Python 3.12 digest and full method text. A later evidence-collection attempt recorded the original no-stdin CLI truthfully: its runtime did not create stdin.bin. The final collector preserves that absence explicitly instead of synthesizing an empty historical file. Historical runs are not counted again as final observations. Private identities use reversible equal-length aliases with separate original/published pins; original records remain in private custody. Numeric JSON is never parsed and rewritten for publication.

## Scope

This covers these four client sites, not every upstream warning site. Other retained warning methods were not executed. Strict bool rejection is general; exact diagnostic type-name spelling is qualified for tested builtins, Python types, static and immutable extension types, not arbitrary foreign mutable C heap types. Underlying SOURCE and 64+1 cold records belong to the original image/client. This overlay does not claim new SOURCE, cold or complete-suite qualification, nor a new capacity result.

For current-main integration, apply the original T to the current deferred-warning-v2 parent and verify the complete inverse; never replace the whole client with the frozen file. `integration/project_current.py` verifies and removes just this increment. Float CI must apply it first, followed by the exact deferred-warning and Complex inverse, before its preserved historical Float check. Existing historical package checks and runtime counts remain separate.
