# Genuine backward-driven training and public F32 optimizer step

The common2322 HIA executable passes all **48 actual training trajectories**
and their complete pure replay. Each trajectory constructs a real triangular
graph, obtains the parameter's gradient by backward, and passes that native
gradient directly to the existing owned SGD optimizer. Parameter, gradient and
momentum snapshots match the independently observed PyTorch states in full
physical and logical bytes, layout, Version and required identity relationships.
No HIA numerical function, frozen case or original comparison predicate was
changed after collecting the actual reference.

The [complete qualification](qualification.json) binds nine original reports
by their full byte counts and SHA-256 values. All results use source
`c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e`
and executable
`e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d`.

| Gate | Complete observed result |
| --- | --- |
| Private actual PyTorch reference | 48 trajectories; 192 backward calls; 432 optimizer calls, including 192 updates and 240 no-gradient steps |
| Native actual Tensor/state differential | Same complete call population, 7,494 frames, 4,560 whole-Owner observations and 480 exact rollback frames |
| Native complete pure replay | All 6,317 files; 3,187,549,440 logical Owner bytes |
| Gradient and count controls | Both complete private-copy mutations rejected; every original file preserved |
| Public F32 `step()` | All 432 successful calls return Python `None`; 48 separate stale-handle controls raise the original native transport error |
| Public complete pure replay | All 6,321 files; every actual public response and the same complete Tensor/optimizer/Owner state replayed |
| Public return-claim control | A changed return claim is rejected after the full original numerical and Owner replay, even after explicitly rebinding the copied event-file hash |

## Independent reference provenance

[GitHub Actions 49594125769](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49594125769)
completed the actual reference collection, complete pure reading, entire private
environment and dependency checks before/after, and final custody binding.
The [official CI record](independent-reference-ci.json) retains the exact head,
job steps and artifact identity. The [complete custody result](reference-custody.json)
binds the actual interpreter and all original observation and source bytes.
The local native and pure gates consume those observations; they do not execute
another local Torch process.

## Public return semantics

The [public native record](public-native.json) and
[public pure record](public-replay.json) qualify the new non-owning F32
`OwnedSGDStep.step()` entry. It sends the original mode-0 request and receives
the complete actual native response. The frontend validates its word-1
acknowledgment and returns `None`; all arithmetic remains native HIA.

The original low-level report retains
`native_mode0_python_none_return_qualified=false`. The new public report records
the additional interface qualification. No historical report is relabelled,
and the kind-3 mode-1 captured-exception interface remains a separate contract.
The 48 stale-handle errors are native transport controls, not claimed PyTorch
optimizer exception matches.

## Fixed population and remaining work

The population digest is
`b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543`.
It covers lower/upper triangles, F32 ranks two through four, non-overlapping
contiguous and transposed parameter layouts, four real updates, learning rate
0.25 and momentum 0 or 0.5. The complete initial capture, two development
harness failures and all subsequent actual/pure/control records are retained
in the separate training48 evidence increment.

[Native gate instructions](../../tests/triangle_owned_training_v1/README.md) and
[public gate instructions](../../tests/triangle_owned_training_public_v1/README.md)
give the concrete commands. Independent integrated default-history CI, broader
optimizer/dtype/layout contracts, full-runtime promotion and the full PyTorch
contract ledger have separate completion requirements. Whole-PyTorch acceptance
remains HOLD.
