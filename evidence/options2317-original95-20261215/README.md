# Exact options2317 complete F64/Half95: official successful run

The complete original F64/Half matrices passed in GitHub Actions run
[49610981602](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49610981602),
job 152779886659, at producer commit
7922260380b70867e2807ff403909cd51a823366. The run and job finalized as success.
At18:48:58 UTC on 2026-12-15 the terminal was
PASS_OPTIONS2317_COMPLETE_ORIGINAL95_WITH_ALL_REQUIRED_LIFETIMES.

| Complete original matrix | Original children | Frames | Checks |
| --- | ---: | ---: | ---: |
| F64 | 48 | 3,360 | 18,480 |
| Half | 47 | 4,085 | 21,253 |
| Both | 95 | 7,445 | 39,733 |

The final gate records 2,706,390 original numerical input values and326 original
entry requests. The log contains 95 individual
PASS_ORIGINAL_CHILD_AND_FULL_REPLAY records with 95 unique stage names.
Their actual counters independently sum to 7,445 frames and39,733 checks.

F64 includes 33 numerical,12 boundary, one original entry and two allocation
children. Half includes 26 numerical,16 boundary, one original entry and four
allocation children. Only f64/entry-00 and half/entry-00 declare
actual_child_reused=true: those two complete native entries already executed
in this same workflow. The complete matrix adds 93 actual native children and
replays all 95. No historical child is substituted for a current execution.

The same workflow also executes all three original view companions and all
five fixed3 data-alias/lifetime children. This gives 103 actual native children
across the complete gate. The7,445 frame and39,733 check denominators are the
original 95 children; companion frames/checks are not silently folded into them.
The entry subtotal is326=87 F64+239 Half, with 199 original refusals and127
explicit successors. All original numerical, refusal, allocation, Owner,
Version, FE, release, byte custody and complete physical replay predicates remain.

The current image has 2,317 HIA functions,42 units and8,826,880 ELF bytes:

- Complete source SHA256: 1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820.
- Complete ELF SHA256: b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8.
- Official full job log:136,376 bytes, SHA256 d5e4cdc01c3bc535ce38c5f04c5d183f812eaa77c36d79287f0700b1f95b3ef8.

The final artifact is16916388659,
hia-options-original 95-49610981602-1,2,651,253,211 bytes,
SHA256 5cad7b2ab073db366bfb3652dffb2d565efae11775f468c7f0a1f977f6df770a.
The producer archive terminal records 72,184 members, no missing inputs and
archive SHA256 34fd01b83b06e8d426bf9c740aa7277aac2108003dd96f868ac8f579c43fe994.
The inner archive and outer GitHub artifact have distinct digests.

official-job.log contains the complete decoded official log. The three official
JSON files retain finalized run/job/artifact API metadata.
terminal-observations.json preserves every actual timestamped JSON status
record, including all 95 full-replay terminals. observation.json independently
recomputes their ordered population, per-family counters and exact same-batch
two-child reuse, and binds every official file identity.

This publication is official log/API readback. It did not download the 2.65GB
artifact or independently rerun its native/Torch/replay workloads. The official
producer executed every required source, fresh-reference, native, pure-replay,
worker-custody and final-readback step successfully before artifact upload.
Artifact transport alone is not numerical evidence.

The three previous full95 attempts remain failures in failed-attempts/, with
their complete logs, finalized metadata, artifact identities and scoped
conclusions. The five earlier entry326 failures are separately preserved in
the sibling original 326 evidence directory. No failed result is relabeled.

The finite original F6448/Half47 migration to this exact options2317 image is
closed by this run. The other33 Original35 groups were not run as one complete
new35-group sweep here. The complete Original35 contract, other native images,
and the full-PyTorch rewrite remain outside this qualification.
