# Complete original unary gates on the common 2,671-function runtime

These adapters bind the complete common source and cold build before and after
execution. They preserve the original numerical, graph, layout, transactional,
Owner, wire, source-identity, CRC and EOF predicates through whole-source inverses.
The runtime source and build procedure are in
`tools/current_runtime/unified_isfinite_logical_not_v1`.

## Observed local results

| Gate | Actual result |
| --- | --- |
| Common cold build | Passed: 51 translation units, 52 compile/link processes, no reused objects |
| `logical_not` native | Passed: all 731 inputs and 731 calls, 156,332 compared elements |
| `logical_not` independent pure replay | Passed: all 7,452 native files and 32 reference files, 5,091 frames and 7,739 Owner observations |
| Floating classification native | Passed: all 262 inputs, 786 calls and 435,456 compared elements |
| Historical F32 gradient-input classification refusals | Passed on this one image: all ten graph inputs and thirty refusal calls |
| Floating classification and gradient-refusal pure replay | Passed: 786 numerical calls plus thirty refusals, all 2,476 frames and 3,594 Owner observations |

The actual source is
`86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8`;
the actual ELF is
`94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8`.
The separate evidence receipt records complete original report identities and
the observed process results. The numerical population is unchanged from its
original gate. Existing actual Torch captures are reused explicitly; these
common-image runs did not start a fresh Torch reference collector.

The logical gate includes 93 graph arrangements, 36 inline gradient leaves,
three output-first lifetimes, 30 malformed-protocol refusals, 30 inherited
binary gradient-domain refusals, seven actual allocation failures, seven
smaller-request recoveries, 738 stale-input rollbacks and 12 retained views.
The recoveries use smaller requests; identical-request recovery is not claimed.
Its independent reader consumes 5,409,746,736 logical Owner bytes across
3,208 unique Owners and 3,862 content blocks. That byte count is decoded logical
content, not physical disk usage.

The floating gate keeps all 262 read-only Owner comparisons, 262 late-output
transaction rollbacks, 262 stale-input rollbacks and every original actual
snapshot. The separate `finite_gradient.py` runs the ten fixed F32 graph inputs
and thirty refusal calls on this one image. It does not count the historical
second baseline as another current execution. `finite_replay.py` requires the
entire 786-call numerical population and all thirty new refusal records.

## Invocation

All paths are explicit. The parent is the exact common 2,662-function source;
the donor parent is the exact repaired 2,547-function source. They are not
interchangeable.

```bash
python -I -S -B tests/unified_isfinite_logical_not_v1/run.py --help
python -I -S -B tests/unified_isfinite_logical_not_v1/replay.py --help
python -I -S -B tests/unified_isfinite_logical_not_v1/finite_run.py --help
python -I -S -B tests/unified_isfinite_logical_not_v1/finite_gradient.py --help
python -I -S -B tests/unified_isfinite_logical_not_v1/finite_replay.py --help
```

The resource profile uses an explicit workspace temporary directory: 464 MiB
of startup headroom, 384 MiB of running reserve and an 80 MiB native-output cap.
The pure logical reader keeps its original 768 MiB address-space and 50 MiB
output caps. The former shared-`/tmp` profile was not executed by these runs.
The resource-only source substitutions are fully reversible and retain the
original numerical and physical-state predicates.

`evidence/native-progress-v1.json` preserves the earlier observation when the
last two stages were pending. `evidence/finite-completion-v1.json` records their
subsequent actual execution and independent physical replay, covering
2,512,292,256 logical Owner bytes. The old paired baseline was not reexecuted
or counted as an additional current image.

No other runtime's numerical qualification is transferred. The separate focused
retained-graph coexistence gate reached a real refusal on its third case after
two cases passed; its complete failed attempt is recorded in
`tests/unified_retained_unary_coexistence_v1/STATUS.md`. Common F64 autograd
coverage, typed protocol 60027, and the original full 35-group baseline require
their own actual runs.
The full PyTorch rewrite and its global operator/system admission remain open.
