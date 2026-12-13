# Combined count_nonzero158 and nonzero159 HIA runtime

This publication contains the complete 1,457-function HIA aggregate in `runtime.hepta` and all 32 actual production source/contract files in `tools/current_runtime/rankn_i64_zero_operations1457_v1`. It combines the two operations in one separately built image. The canonical 800-function default is unchanged.

## Actual source and cold-build gates

| Gate | Actual result |
| --- | --- |
| Complete source composition | All 12 operation bodies are preserved exactly. The other 1,444 parent bodies and public entry remain unchanged. Whole 1,445-parent and both 1,451-component sources are recovered byte for byte. |
| Source gate ffd2 | 40 new variants / 80 source-identity refusals, all 20 inherited variants / 40 refusals, and 41 complete typed parser diagnostic roundtrips passed. All 212 source inputs and 28 partition units remain bound to the fixed limits. |
| Independent cold build 10151 | 28 objects were rebuilt and linked through 29 successful tool processes. No previous object was reused. The complete 6,127,616-byte ELF SHA256 is `d04effe8f59f6cb36a02b4a285751cf375ff5f267a5fedfb653a862a557b0837`. |

The aggregate is 4,751,736 bytes with SHA256 `b4f2174954bd943ad3cbede39a5caa516a794eb810dea760a3681712bcfc64c5`. The build has 1,457 core functions plus the original 18 RNG and 10 Owner support functions. Required stack is 175,696 bytes: 171,600 for the maximum path plus the unchanged 4,096-byte reserve. The complete original SOURCE/cold receipts, scripts, inputs, derivations, physical reports, and root reviews are included.

## Preserved metadata correction

The original SOURCE capsule recorded an incorrect 0600 mode for the physical SOURCE report, contract, and partition report. The separate `source-physical-mode-correction.json` binds the actual 0644 modes to the same versions, sizes and hashes. The original capsule remains unchanged. All 31 production source-file modes were already 0644 and remain so in the committed product tree.

## Qualification boundary

The two separately qualified 1,451-function images provide source provenance. Their numerical results do not qualify this new combined ELF. Its independent 82,274-case count_nonzero and 6,756-case nonzero native runs and pure replays remain separate gates. One cold build does not establish two-build reproducibility or default promotion. The large native ELF, objects, frozen reference observations, and native records remain external inputs identified in the original receipts. Full upstream schema/autograd/backend/system coverage remains open; the frozen 2,590 schemas, 688 derivatives, and 17 system requirements are unchanged.

Historical source README/status fields are kept as originally captured. This evidence page records the completed source and cold-build results without transferring numerical qualification.
