# Independent final pair and live-client review

Reviewed native image `b2f3dfcfa10eb8e68f4b755a5bc994364dfafdc0a95fe8baccf9c9755702eb5c` and the exact fourteen-module live client in `client/heptatorch`. No blocker was found in the admitted bounded pair/view domains. This review does not establish an unrestricted PyTorch rewrite.

## HIA composition and shared-root ownership

An independent comparison of the aggregate sources found exactly four edited functions and three additions. All other function bodies and all existing signatures are byte-identical to the qualified R43+sibling basis. In particular, `r41_selfmul_parent` and `r41_selfmul_backward` preserve the low-rank guard, checked sibling fallback and previous layout/version behavior. `compose.py` validates inverse replacement and moves complete definitions into its new unit without rewriting their bodies. Exact comparison results are in `source-composition-review.json`.

The pair walker processes the newer descriptor before its older parent and merges when both frontiers reach the same descriptor. Merge allocates a fresh gradient, copies the first contribution, adds the second, checks finiteness, then consumes both scratch ownership flags. The copy and addition write into the fresh version-zero result without incrementing either incoming contribution's version. This prevents an incidental temporary accumulation version from becoming the first leaf gradient's version.

Retained view capture allocates an independent gradient and retains the new binding before releasing the old binding. Terminal leaf accumulation retains the first owned contribution; subsequent accumulation updates the existing leaf gradient and increments its version once. Command cleanup releases consumed temporaries while retained/leaf gradient references protect live buffers. Same-object operands delegate to the preserved selfmul path. Both operands retain independent saved checks; freed/SavedVersion refusal behavior and external seed validation remain in the checked paths.

The twenty-iteration traversal guard accommodates two admitted paths of at most eight tracked views each plus their leaves. The parent reported probes rejecting the ninth view during construction before pair execution. Arbitrary deeper graphs remain outside this bounded scope.

## Python owned references

Each successful nonzero native gradient getter returns an owned public reference. When `_wrap` reuses a cached Python Tensor, the helper releases exactly the extra reference acquired by that getter without marking the cached object released. A new wrapper retains its first owned reference. The Tensor gate covers cache lookup, wrapping and balancing. Query96 routes 2/4/5/6 use the established inspection protocol; binary output rank-N propagation selects the correct descriptor transport. No Tensor numerical algorithm is implemented in Python.

Fourteen native lifetime cases cover F32/F64 ranks 0/1/2/3/4/5/64, sixteen cached reads before release and sixteen after private-gradient republication. They require exact stale status1 for both public handles, preserve held gradients after target release, audit successfully and close cleanly. A negative control reverses only cached getter balancing while retaining the corrected inspection protocol; all four selected F32/F64 rank0/5 cases reproduce released handles remaining live.

## Existing test change and final verification

The unchanged assignment35 suite was run first. Its original failure is preserved. One mocked getter test supplied the gradient handle for every native command, including the newly required reference-release command, causing a release-acknowledgment ProtocolError. The update supplies 91(handle) followed by 147/1/5 acknowledgment1, asserts both exact calls, and requires the cached wrapper to remain unreleased. Three focused tests add legacy41 balancing, first-reference retention and invalid-release-acknowledgment rejection. Numerical, lifetime and native refusal expectations remain intact.

Unchanged mode34 and diagnostic3 passed. Updated assignment38 passed. Final-client lowrank100 and byte-for-byte replay100 passed (7010 frames), live32 passed, and reference-lifetime14 passed. The complete original logs and raw traces are in `raw-review.tar.gz`.

## Integration

Copy `client/heptatorch/_tensor.py` and `client/heptatorch/_native.py` as the reviewed implementation bytes. `client-index.json` pins all fourteen modules and matches the layout agent's v2 client exactly. Copy `test_frontend.after.py` to `tests/python_grad_assignment_r42_v1/test_frontend.py`. `reference_lifetime.py` is a standalone actual-HIA regression driver suitable for that test directory. The original test and exact diff are included. No root repository file was edited by this review.
