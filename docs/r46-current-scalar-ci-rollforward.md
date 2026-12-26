# Current scalar CI rollforward

The three scalar workflows failed against commit `14f838056aa518712b4e04d90b273d97b2b9d426` when their frozen source inverses encountered later, already published binding changes. Their recorded historical behavior replays passed. This change restores the current-source checks while retaining the historical transforms, independent verifiers, reference predicates, package locks, and resource limits.

## Exact compatibility changes

The warning projection previously required the warning-control export block at the end of `__init__.py`. The current initializer also exports `is_nonzero`. The new outer projection accepts the exact reviewed 67-byte export suffix, passes the historical initializer to the original pinned projection, and proves complete forward/inverse restoration with that suffix retained. Unknown, missing, changed, or duplicate export blocks are rejected.

The floating-scalar transform originally inserted its exact 668-byte method immediately before the old `Tensor.__bool__` method. Current code delegates truth conversion to native `is_nonzero` and contains later methods between the two. The new outer scalar projection retains the original pinned complex/deferred-scalar inverse, projects the exact truth delegation to the historical insertion anchor, and explicitly relocates the unchanged historical float method. Restoring the original byte offset and truth body must reproduce the entire pre-projection source. The original floating-scalar transform and independent verifier then run unchanged.

These projections operate only inside static validation. This commit changes six CI/support files and this validation record; it does not replace the current tensor methods or native implementation.

## Executed validation

| Check | Actual job | Result |
| --- | --- | --- |
| Original floating-scalar recorded replay | `1a2b2de6890-d253-306ce` | Exit 0, complete stdout/stderr |
| Original complex-scalar recorded replay | `1a2b2de5ccd-d253-306c8` | Exit 0, complete stdout/stderr |
| Original warning-control recorded replay | `1a2b2de554f-d253-306c5` | Exit 0, complete stdout/stderr |
| Exact current complex-scalar workflow check | `1a2b2dffa2e-d253-30710` | Exit 0 |
| Exact current warning-control workflow check | `1a2b2dfdd2c-d253-30708` | Exit 0 |
| Exact current floating-scalar workflow check | `1a2b2e91457-d253-30807` | Exit 0 |
| Current projection regression script | `1a2b2e91db1-d253-30809` | 14/14 checks; 11 required rejections |

The final complex and warning workflow bodies are byte-identical to their executed checks. The final validation workspace contains the same frozen inputs and current binding bytes. The float check uses the final adapter and final workflow body. The two failed intermediate float checks remain recorded in the companion JSON.

The regression script checks current and historical initializer handling, preservation of unrelated current source bytes, exact current truth delegation, and rejection of altered/duplicate exports, modified warning controls, changed/duplicate truth methods, an unreviewed legacy truth body, and tampered original projection modules. The floating workflow runs this script after its existing replay and source checks.

## Scope and reproducibility

The three workflow files retain their existing historical replay commands, package checks, reports, original reference comparisons, and resource limits. Their sparse checkouts and path filters include the new projection files. The float workflow also includes `tools/current_runtime/test_current_scalar_projections_r46.py`.

The companion [validation JSON](r46-current-scalar-ci-rollforward.json) records exact new file identities, actual job IDs/nonces, complete output text and digests, failures retained from the two intermediate revisions, and the frozen-input preparation identity. These are local executed results; the subsequent GitHub workflow runs are separate executions.

The static checks bind existing recorded behavior and verify current source compatibility. They do not execute new native behavior, rebuild the HIA image, or establish full PyTorch API coverage.
