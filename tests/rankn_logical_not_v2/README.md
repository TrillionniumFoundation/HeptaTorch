# Complete logical_not qualification on route 60026

This revision executes the same complete ordered population as the archived standalone 60025 candidate: 731 cases, 731 calls, 638 noAD fixtures and 93 original graph fixtures. The cases source and population digest remain byte-identical. Of the graph fixtures, 48 directly apply logical_not to an AD source and 45 independently retain an AD input graph while applying the unary operation to the first harness operand.

The native request and response checks use 60026. Full inherited native predicates, layouts, physical and logical value comparisons, storage independence, graph observations, versions, every stale-input rollback, 30 malformed requests, 30 unchanged legacy AD refusals, and all seven allocation-failure/smaller-recovery pairs are retained. Whole-producer transformations restore every original source byte through explicit inverses.

Fresh reference collection uses the actual pinned Torch 2.15.0+cpu build, AVX2 and one thread, with complete process streams and captured source/loaded-member identities. It does not substitute scalar `eq(x, 0)`: that operation has different preserve-layout behavior on 18 exploratory fixtures.

```sh
python -I -S -B tests/rankn_logical_not_v2/collect_reference.py \
  --python /absolute/path/to/pinned-venv/bin/python \
  --output /absolute/path/to/new-reference
python -I -S -B tests/rankn_logical_not_v2/run.py \
  --binary /absolute/path/to/new-build/native/heptatorch \
  --build-report /absolute/path/to/new-build/native/build.json \
  --parent-source /absolute/path/to/2547/aggregate.hepta \
  --reference /absolute/path/to/new-reference \
  --output /absolute/path/to/new-native-records
```

The original `run.py` resource profile remains available unchanged: at least 1.1 GB free in both output and `/tmp` at entry, 700 MiB throughout, and the existing memory/output limits. `run_bounded.py` provides an explicit alternative for the shared temporary filesystem. Its 80 MiB output cap holds more than twice the complete prior 38,395,904-byte allocation; its startup floor is the full 700 MiB running reserve plus that entire cap, 780 MiB. The running reserve, memory limits, full 731-case population and all seven real OOM/recovery pairs are unchanged. Both the complete gate and its resource function have exact original inverses. The actual native result explicitly identifies this resource profile and does not claim execution under the original 1.1 GB startup profile. `resource-budget.json` binds the complete original footprint report, and all budget adapter sources are captured with the actual execution.

Use `run_bounded.py` in place of `run.py` for that profile. The runner captures complete raw sessions and shared Owner blocks for independent full replay. `replay.py --native ... --reference ... --build-report ... --parent-source ... --output ...` reads all original records using the same complete numerical/control predicates and independent original wire and Owner readers, without launching native or Torch processes. A successful finite gate does not complete a PyTorch declaration, derivative, system contract, other backend, or untested dtype/domain.
