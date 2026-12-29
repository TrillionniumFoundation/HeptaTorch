# Complete physical source census for the channels-layout image

The latest diagnostic index counted all four new `to_tensor` calls as imported.
The complete physical parser instead finds one imported `dptr` call and three
calls to the same unit's local `getw` function. The all64 imported-call count is
**25,246**, correcting the recorded **25,249**. No source, client, or native bytes
change. The original index remains in `ORIGINAL_SOURCE_INDEX.json`.

`tools/current_runtime/source_census.py` verifies all 110 source/client members
and invokes the pinned original builder's complete source parser. It checks all
64 partitions, complete aggregate bodies, parameter/result bounds, exports,
provider signatures, effects, dependency acyclicity and the original limits.
It then counts every call occurrence in its own unit, retaining per-function,
per-target and per-unit counts in the complete `CENSUS.json` archive member.

| Population | Functions | Blocks | Instructions |
| --- | ---: | ---: | ---: |
| Aggregate Core | 4,460 | 44,257 | 211,197 |
| All 64 units, including support | 4,488 | 44,404 | 211,891 |

All64 calls comprise 25,246 imported occurrences and 26,701 local occurrences.
The runtime SHA-256 remains
`51885f8302c93eb8ff1905dfc690533abca8671640a53b3ae19fc1847099708e`.
The corrected index SHA-256 is
`1ece8af17b26abf3603438e27d100c2c09993ed4098f82619cbb5e761fda026d`.

The actual census exited zero in 5.730974 supervisor seconds, under an explicit
180-second timeout and 2-GiB address-space limit. This is a separate census
execution, not a complete SOURCE semantic admission. `RUN.json` and both output
streams preserve the actual command and process result.

Four complete-source controls verify that the original incorrect count is
rejected by default, an incorrect function count is rejected even with count
correction enabled, a changed source identity is rejected, and the corrected
index passes unchanged. All rejected runs leave their output absent. Four
additional unit regressions cover repeated imports, the exact one-import / three
local-call pattern, partition-local classification and undeclared-call rejection.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/source_census.py \
  --assembly /absolute/path/to/candidate \
  --index /absolute/path/to/DIAGNOSTIC_SOURCE_INDEX.json \
  --output /absolute/path/to/fresh-census \
  --correct-imported-call-count
python3 -I -S -B tests/test_source_census.py
```

Omit the correction option to require an already-correct count. The assembly can
use either `canonical_client14` or `canonical-client14` for its canonical tree.

`RECORDS.tar.xz` retains the complete 2,161,736-byte census, both index versions,
all complete-source control results and process records. Its SHA-256 is
`4eb97b38ad54c13f7b03eb6420a20dfd2eca46b1092a060aed1c4d1c89362614`.
`SUMMARY.json` is a readable projection of that complete census. Full SOURCE
models, native behavior and full PyTorch qualification retain their own gates.
