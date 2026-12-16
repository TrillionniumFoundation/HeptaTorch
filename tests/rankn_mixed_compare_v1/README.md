# Complete native mixed-dtype comparison gate

The fixed population contains **1125 cases and 6750 actual Torch calls**, with 6720 successful comparisons and 30 incompatible-broadcast errors. Every case executes all six operations (`eq`, `ne`, `lt`, `le`, `gt`, `ge`). The collector executes the real fixed Torch wheel; native predicates compare the complete physical and logical observations with its literal output, including Bool bytes and layout.

Population SHA256: `562a43998f8da7a4548927520cc94649b593d9aa60d6b3d4f3acefd1b23b2eaf`.

## Coverage

| Population | Cases |
| --- | ---: |
| Every dtype and rank 0–64 | 390 |
| All ordered dtype pairs and rank-zero categories | 144 |
| Left stride-2 and right gapped inputs | 72 |
| Conversion boundaries | 36 |
| NaN and signed-zero patterns, vector and tail sizes | 100 |
| Mixed-conversion and broadcast geometry | 144 |
| Channels-last layouts | 24 |
| Empty tensors | 24 |
| Singleton geometry | 24 |
| Same-input comparisons | 24 |
| Retained noAD views | 24 |
| Noncanonical Bool source bytes | 12 |
| Complete F16/BF16 raw-word patterns | 4 |
| Wider raw-word patterns | 2 |
| Incompatible broadcasts | 5 |
| All 65,536 raw Bool byte pairs in dense, stride-2 and gapped layouts | 3 |
| Differentiable F32 leaves, either operand, all other dtypes | 72 |
| Differentiable views, clones and clone-of-view inputs | 18 |
| The same differentiable clone as both operands | 3 |

The 93 differentiable-input cases include 36 inline F32 leaves at ranks 0, 1 and 4. Leaves also cover ranks 5, 32 and 64. Graph cases at ranks 5, 32 and 64 retain real view or clone ancestors after their public handles are released. All Bool outputs remain independent of those graphs. The three same-clone cases additionally replay all six comparisons, drop the new Bool output first, and compare every original input/graph/Version/Storage witness byte afterward.

## Complete predicates and source custody

`native.py` derives the whole frozen minmax executor through an exact inverse. Only opcode 60023 and the required Bool result dtype are specialized. All original numeric, layout, Version, Storage, complete input-witness, temporary-owner, release, stale-handle and transaction predicates remain present.

`reference.py` similarly retains the complete original actual-Torch producer through an inverse. The added gradient collector observes the real leaves, views, clones and final sources before and after every comparison. It clears the input graph references and checks the surviving Bool results.

`observer.py` binds five complete frozen reader files. Both original 84-word Tensor decoders are retained: complete noAD descriptors use the noAD reader, and high-rank differentiable graph rows use the original clone reader. Six explicit population substitutions combine their complete global resource census. A low-rank differentiable factory leaf must additionally match an independently verified complete factory witness with only its requires-grad word changed. This does not claim general low-rank graph decoding. Missing or altered witnesses are rejected.

`gradient.py` retains the original complete public metadata predicate through an inverse that replaces only its zero requires-grad word with the independently decoded actual flag. Every graph input, hidden parent and previous output is compared byte for byte throughout successful comparisons. All temporary casts are required to disappear from the complete live-owner population.

`run.py` proves the complete inverse of the original gate while changing the fixed case counts, output dtype and explicit input-domain dispatch. Reference checks retain whole compressed-file hashes, gzip EOF, exact ordered recipe identity, unique case identity, complete original process stdout/stderr and exit status, loaded Torch members, and captured producer bytes. Native checks bind every compiler output and the full reconstructed source before and after execution.

## Controls and actual allocation failures

The complete run includes 45 malformed-protocol, wrong-handle and transaction-prefix refusals; one request-local construction/comparison success; and 30 refusals proving that the existing 60018 copy and 60022 minimum/maximum entries still reject their old gradient domain.

A separately observed native child has a hard and soft `RLIMIT_AS` of 24 MiB. Each of the six actions must fail with status 3 in five concrete allocation stages: left conversion, right conversion after a successful left conversion, Bool output after both successful conversions, same-dtype Bool output, and conversion of a differentiable left input. The admitted large broadcast shape is 4096×4096, at the existing factory limit of 16,777,216 elements. The independent allocation diagnostic verified that its 16 MiB Bool output, alongside the actual loaded process mappings, fails under this unchanged 24 MiB child limit. Every failure compares the complete Owner bytes and pointer and publishes no partial result. Each stage is followed by all six actual smaller-reference comparisons. These are **30 genuine allocation refusals and 30 smaller recovery calls**, not identical-large-request recovery claims.

## Execute the complete gate

Collect the fixed actual reference using the original virtual-environment interpreter path:

```sh
python -I -S -B tests/rankn_mixed_compare_v1/collect_reference.py \
  --python /absolute/path/to/torch-reference/bin/python \
  --output /absolute/path/to/fresh-reference
```

Run the full native population against the cumulative CLI build:

```sh
python -I -S -B tests/rankn_mixed_compare_v1/run.py \
  --binary /absolute/path/to/extensions2537/native/heptatorch \
  --build-report /absolute/path/to/extensions2537/native/build.json \
  --parent-source /absolute/path/to/extensions2537/minmax/aggregate.hepta \
  --reference /absolute/path/to/fresh-reference \
  --output /absolute/path/to/fresh-native-output
```

There is no partial-population success option. The execution resource monitor uses the authorized `/tmp/HeptaTorch-mixed-compare*` task outputs, requires at least 1.4 GB free space and 2 GB available memory at start, and checks the authorized 600 MiB task-output allocation budget and 700 MiB free-space floor at batch boundaries. This budget explicitly includes both the complete retained failed first run and the complete second run. A resource refusal is not a test pass.

## Recorded execution

The full reference at `/tmp/HeptaTorch-mixed-compare2537-reference-v1` passed all 1125 cases and 6750 actual calls, with clean exit 0 and complete stdout/stderr EOF. Its complete observations SHA256 is `b85112a70bb025a32db0b105249384fd76452253969f4ffc6e71934b2e6c95d4`.

A six-case native union diagnostic passed the rank-0/4/5/64 leaf, retained-view, clone-of-view and same-clone paths on the cumulative ELF. Its earlier attempt is retained: a new harness geometry dictionary omitted `storage_elements`, producing `KeyError` before the view request was sent. The harness now takes that size from the independently verified factory descriptor; no HIA body, numerical expectation or original reader changed.

The first full attempt completed all 1125 numerical cases and the ordinary protocol controls, then failed while creating the first 8192×8192 allocation fixture: the factory rejected its element count before any comparison was attempted. That whole run remains FAIL and all raw data and original ten producer files are preserved. Only four resource-fixture dimensions changed from 8192 to 4096; a separately recorded budget authorization permits retaining the failed run alongside a complete fresh second run. The independent corrected allocation diagnostic passed all 30 OOM cases and 30 smaller recovery calls with the original 24 MiB child limit. No HIA body, actual reference, numerical predicate, Owner predicate or expected status changed.

**The complete second run passed** on the same cumulative source `a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a` and ELF `1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42`. It executed all 1125 cases / 6750 comparisons afresh, compared 3,000,516 elements, completed 2748 input conversions, and passed all gradient, protocol, lifetime and allocation checks. There were 14,279 native frames and 18,104 complete Owner observations across 73 clean exit-0/EOF sessions. The lossless Owner CAS retains 12,821,329,792 cumulative raw observed bytes through 31,861 unique blocks and 11,477 unique owners.

The full native report is `/tmp/HeptaTorch-mixed-compare2537-native-v2/report.json`, SHA256 `680f78eb57b2a8f709aff51b38bfaf3c577f60d94d6966ee83dfcf95577a2601`. Public compact evidence is `evidence/result-v2.json`. Complete execution raw data, both failed attempts, two cold builds, the original ten producer files and all exact source revisions are persisted in the private checkpoint `HeptaTorch_MixedCompare2537_CompleteCheckpoint_20261216.tar.gz` (120,628,766 bytes, SHA256 `9e5ac976a5775cd98319b3587863f3826041073055725df56edf7537af5e769d`). The PAX archive was read back in full: 88,794 files, 441 directories, every file byte/hash/mode, exact member census, source-tree stability and gzip CRC/EOF all passed. Its complete manifest and readback records are also saved in the companion index (9,392,625 bytes, SHA256 `b91cc54a7b6d1143b0c78b1a928e60cb18d5dd242450787f54c1d33b8e644415`). Both saved files have verified Library identities and version attributes; private IDs are not published. The 1554-call exploratory probe, the six-case diagnostic, the full actual reference, cold builds and formal full native qualification are separate evidence populations.
