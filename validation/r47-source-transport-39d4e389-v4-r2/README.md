# Actual complete SOURCE transport v4-r2: timeout

The original complete SOURCE ran under its unchanged 180-second / 2-GiB cgroup contract and timed out. `actual/FINAL_REPORT.json` records `FAIL_ACTUAL_C6D8_VIEW_COMPLETE_SOURCE_AND_ALL_ORIGINAL_MODELS`. No complete SOURCE admission, final index, or complete parent collection is claimed.

The durable desktop job is `1a2bf9bdbd4-49c7-fcb4`. The source supervisor receipt records exit 1, 180.52146985699073 seconds, a successful observation check, and no outer supervisor timeout. The observed unit itself ended with `Result=timeout` and signal 15. Complete stdout/stderr and unit/cgroup observations are under `actual/receipts/source-transport-39d4e389-v4-r2/`.

`proposal/` contains the complete small records from the physical child, original query groups, original three-group child, graph group, and binding prelude. Their completion is not a replacement for the failed single complete SOURCE run. The memory peak of 1,739,571,200 bytes is from child-recorded cgroup snapshots; no later parent terminal peak is inferred.

## Complete evidence locations

The executed root on connected host `desktop` is:

`/home/qian-qi/HeptaTorch-work/r47-source-transport-39d4e389-v4-r2`

`collection/MANIFEST.json` identifies all 123 original collected artifacts. The complete remote archive `collection/RECORDS.tar.gz` is 24,436,119 bytes, SHA-256 `0578b50b5489121677dac09c58a3cebd2f82b5883320af02afdebb7fc9d14c58`. It contains 68,564,056 uncompressed bytes and remains on that host.

The local `collection/COMPACT_RECORDS.tar.gz` is 636,881 bytes, SHA-256 `5015a807654ea9363924e2404a1b2674a8967a26e266ef249d2599fa65c684b1`. All 119 included complete members were individually byte/hash checked and extracted. The complete 81-file executed control closure is published under `tools/current_runtime/source_gate_transport_r47_v4/controls/`.

Four larger original artifacts remain in the full connected-host archive, without truncation or replacement:

| Original member | Bytes | SHA-256 |
| --- | ---: | --- |
| `proposal/physical-gate-child/RESULT.json` | 46,926,677 | `088dbc52103b6ade9b1364cad0335a6d7596fae79d5a16f226053d109b4626ca` |
| `proposal/PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib` | 8,744,209 | `94cfb65a56441f5897f1a9f9b888790d3adacb4629111677eaa8d0a1ba6a93a6` |
| `proposal/full-semantic-core/OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib` | 7,653,697 | `8d7f5b4d60431d865c3ff108c3c9c93677b3a789493a39dcac8bfd9ea2cb0235` |
| `proposal/COMPLETE_CURRENT_VIEW_MODEL_BINDING.json` | 1,949,508 | `9242f5066887a35abd6cf767fe3caabbdd6e4424f0b8e5a12e0a4454fe494672` |

`collection/TRANSPORT_PROOF_RECHECK.json` records an actual postrun reconstruction of the complete early physical proof from the original return. The complete physical return matches the v3 byte identity. Both the reconstructed JSON value and every canonical decoded byte matched the early proof. This check does not turn the timeout into a SOURCE pass.

The related tools package contains the reversible preparation, independent dependency review, failed prelaunch naming attempt, separate serialization experiment, and completed standalone original Owner profile. That Owner profile ran outside this failed SOURCE cgroup and is explicitly scoped as a separate diagnostic result.
