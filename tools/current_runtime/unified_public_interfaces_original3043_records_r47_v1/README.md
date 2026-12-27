# Unified interfaces: complete original3043 records

This package preserves the complete fixed 3043-case reference, original plan and strict comparer, the 822e base observations, both unified interface observations, complete native reports, original controllers and request inverses, complete deltas, and actual wire/Owner readback reports.

The base matches 175/3043. Both unified interfaces match 179/3043, with only cases 2788–2791 changing and no matched regression. The remaining 3039 observations are identical to the base. All 3043 matching and canonical observations are byte-identical. The 2864 remaining differences and all three actual native comparison exit-1 records remain explicit.

Actual matching readback verified 239705 frames; canonical verified 184551. Each verified 12957 Owner snapshots, 48 clean native/replay exits, 17015 original artifacts and 1707 watched inputs. These are records of the complete original collectors; the portable command does not rerun native, wire execution or process-memory reads.

Run from the repository root with a fresh output directory:

```sh
python3 -I -S -B tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1/materialize.py --output /tmp/heptatorch-unified-original3043-records
```

The command verifies all archive files, re-executes the exact original strict comparison on all three complete observation sets, reconstructs every original DIFFERENCES byte identity, verifies both complete deltas and every recorded actual job's full request/stdin/output/exit and API evidence. It emits COMPLETE_COMPARISON_REPORT.json and RECORD_IDENTITIES.json.

The first matching-delta attempt used an incorrect parent report path and failed before reading observations. Its complete failed execution and the explicit request correction are retained. The actual parent report bytes and digest, original comparer, population and resources did not change.

The independently published unified_public_interfaces_r47_v1 package reconstructs interface sources. This records package does not reconstruct HIA sources or execute the compiler, native runtime or Torch. Default development admission, the 1208/2582 public gates and full SOURCE/PyTorch qualification remain separate.
