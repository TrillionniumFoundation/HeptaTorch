# Complete native HIA dimensions-list I64 validation code and measured results

This increment includes all 87 producer source files and all 25 independent replay source files for the exact 1409-function candidate. Opcode 152 covers a fixed CPU no-gradient I64 rank0..64 subset of sum, amin and amax with dimensions lists, keepdim, empty tensors, signed-axis refusals and noncontiguous/offset/gapped/broadcast/overlapping layouts.

| Operation | Success | Expected rejection |
| --- | --- | --- |
| sum | 34656 | 10450 |
| amin | 24508 | 20598 |
| amax | 24508 | 20598 |
| Total | 83672 | 51646 |

Actual native job 1a2694d7ccb-10ced-d5d3 passed all 135318 frozen cases in 1045 geometry children plus one protocol child. It verified 17 snapshot fields, 144291 complete snapshots, 59574 input witnesses, 117 protocol refusals and 8 late-failure transactions. Physical evidence comprises 69730 frames, 277600 Owner observations, 19011 Owner objects and a 25295-file native record census.

Actual independent job 1a26969fbd5-10ced-d857 consumed the complete ordered cases and all physical records without running HIA, native subprocesses or Torch. It reconstructed the complete native report, ordered actual stream, child-process table and Owner manifest.

## Identities

HIA source: 5c43e415e0a83df16c35dadba1f205bb2417db9fdd47d5a9db3d1eda44d73642.
Native executable: 18df12592d3f4cde6070f1bb2e1813fd58ec82fce6027ac5e5e50e3d0362cff7.
Cold-build report: 9a289cb4ddb4cf6542b62db4afaaf4d168644c9180aca8d3644d1f1f92bf3b95.
Producer contract: a66fc0439ca9fbb26eaf0fe9f8ee2c39c2e4ff64d3409c475b2931f1ec486fef.
Pure contract: d2b37fd48762a5f05d3af592a6b7c6b77eeb282188e955b2440475c731e975d4.

Whole source inverses and earlier source revisions are retained. Pure-v4's original refusal remains in the sources. Pure-v5 binds one exact empty H metadata entry separately from native records; every other missing or additional entry fails.

## Delivery limits and open work

The 529 complete source, cold-build and fixed-reference originals are recoverable from the split archive committed in 4ec235711e8a3741accaf3a5058ffff9a7585534. This commit publishes complete code, source manifests/deltas, actual H authorities and full result reports. The 25295 native data files and large frame/Owner records remain on the execution host and are not claimed as completely packaged here.

A separate 12-role resource run failed at the original 120-second read deadline when recovering its largest 128 MiB request after seven completed roles. This numerical/pure pass does not close that performance blocker. Earlier eight-role results belong to an earlier candidate.

Full upstream closure remains 0/2590 schemas, 0/688 derivatives and 0/17 systems. canonical800 is unchanged. Function counts and bounded numerical cases do not establish whole-PyTorch completion.
