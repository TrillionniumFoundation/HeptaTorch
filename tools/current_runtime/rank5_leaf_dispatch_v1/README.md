# Native rank-N leaf gradient dispatch

The cumulative four-function candidate includes the F64 detached-owner and
same-frame canonical-handle repairs, then repairs two rank-N leaf entry points.
Untracked admitted floating leaves return no gradient; tracked rank-N leaves
reach the existing scan AD backward implementation with its seed, binding and
graph checks. Function signatures, imports, exports and partition placement
are preserved.

Use a complete tracked3924 native build as the basis:

```sh
python3 -I -S -B tools/current_runtime/f64_detach_owner_v1/build_candidate.py \
  --basis /absolute/tracked3924/paired-native/native-first \
  --change tools/current_runtime/rank5_leaf_dispatch_v1 \
  --change-spec source-change-v3.json \
  --aggregate /absolute/tracked3924/tracked-leaf-v4/generated/aggregate.hepta \
  --output /absolute/new/leaf3924
```

The fixed baseline contract checks all 31 source/object pairs and all fourteen
original limits against the actual basis. All 31 units are cold-compiled;
the 27 unaffected objects reproduce byte for byte. The full source inverse
recovers every original byte. The resulting 13,643,776-byte executable has
SHA256 `ad3685ab64cc79a48c43068bbb0ae710603e6f21e6b9f76d02c80a5a85224151`.

The original detached-leaf matrix improves from 24/50 to 46/50 with the owner
repair, then to **50/50** with all four repairs. The unchanged same-frame
reference matrix improves from 8/24 to **24/24**. The existing rank-N26 and
Tensor21 regressions also pass. These final four matrices contain 122 clean
native processes and 2,725 complete request/response frame pairs.

Run the native cases with the exact candidate executable and SHA256:

```sh
python3 -I -S -B tests/f64_detach_leaf_v1/run.py \
  --binary /absolute/new/leaf3924/heptatorch \
  --sha256 ad3685ab64cc79a48c43068bbb0ae710603e6f21e6b9f76d02c80a5a85224151 \
  --output /absolute/new/leaf50
python3 -I -S -B tests/f64_detach_leaf_v1/check_references.py \
  --binary /absolute/new/leaf3924/heptatorch \
  --sha256 ad3685ab64cc79a48c43068bbb0ae710603e6f21e6b9f76d02c80a5a85224151 \
  --output /absolute/new/reference24
```

The broader Saved/Version matrix retains separate F32 rank-N fill and F64
view/retracking failures. Tracked F64 all-element sum is a separate native
implementation task. The 17 complete subsystem contracts remain HOLD.
