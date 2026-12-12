# Opcode 157 cumulative-extrema record scope — revision 2

This revision corrects the final scope paragraph inherited by the frozen 157 producer's `record-schema.md` and the additive-count wording in the first external correction. It is a documentation correction only. The complete 161-file producer, its source contract, all predicates, fixed reference observations, SOURCE results and existing execution records remain unchanged. This correction grants no numerical qualification and transfers no predecessor result.

## Exact inherited text being corrected

The inherited file is `tools/current_runtime/rankn_i64_cumextrema_qualification_v2/record-schema.md`, 4,003 bytes, SHA256 `ae43a734375d6ded17ba3be602475006399310694dd07950686cf9482678d027`. Its last paragraph is 519 bytes including its final LF, SHA256 `5ee41e574379244c88e86ab157781e88f93ae23ebaae1b4ac3350e936d85f175`. That paragraph still names opcode 156, source 1437 and the old 21,422-case / 1,666-geometry / 14,758-output / 6,664-refusal / 140-protocol scope. Those figures describe the predecessor and do not describe this producer.

The current producer contract is SHA256 `c92fc7fb0dc712066ac88bc24c267aa0dd71afbb03725c83128f4c86d183253b`. Its own SOURCE task is `1a26a90731e-10ced-f245`. The actual `gate.py`, `qualify.py`, contract and precise native intent consistently bind the following scope.

## Correct opcode 157 scope

| Item | Fixed count or requirement |
| --- | --- |
| Reference cases | 43,264, in their original order |
| Numerical geometries | 1,691 |
| Numerical and protocol children | 1,692: all geometry children plus one separate protocol child |
| Successful reference cases | 29,736 pairs |
| Public result Tensors | 59,472: one values result and one indices result per successful case |
| Fields per result | All 17 fields for values and all 17 for indices |
| Original reference refusals | 13,528 IndexError cases, each requiring ABI status 2 and complete Owner rollback |
| Successful batches | 3,093; at most 12 pairs / 24 long-lived result Tensors per batch |
| Total protocol refusals | 139, including the eight late-failure transactions |
| Late-failure transaction subset | 8 of those 139 protocol refusals |
| Version witnesses | 59,472: separate observations for the values and indices Versions |
| Survivor observations | 29,736, with the two release orders exercised |

The 13,528 numerical refusals are separate from the 139 protocol refusals. The eight late-failure transactions are a subset of the 139 protocol refusals, not eight additional protocol cases. In the frozen `gate.py`, every `refuse(...)` call increments `protocol_refusals`; a call with `late=True` also increments `late_failure_transactions`. This revision changes only the explanation of those existing counters.

Both result Tensors must have distinct Tensor, Storage and Version identities, also distinct from the input. Every extended result geometry has its own checked geometry ownership. Both owning payload handles must be released once; the repeated values handle in the success-record header carries no extra ownership. The surviving result is checked before its own release. The original input witness remains unchanged throughout.

The Version-independence witness uses an empty alias and the existing no-grad typed fill, followed by release of that temporary alias. The resulting Version changes and all unchanged non-Version observations are compared against the frozen Torch evidence. This does not implement or qualify `Tensor.add_`. There is no OOM qualification or separate proof of first-output versus second-output allocation failure in this finite gate.

## Source, image and record binding

The exact candidate is the independent 1,443-function source, SHA256 `fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0`, with its own 28-unit build and ELF SHA256 `bd9a336ee1beb5903b500a1fdd34f2800e2ffee95dc381b1f62398398258e830`. The fixed reference observations are SHA256 `f977fa76d901fcee0ae171d1fd71fd0e2b7a90d24953501b947baa46b09ab883`.

The deterministic report must be reconstructed in full from every original request, response, ordered event, complete Owner object, EOF and result row. The native directory remains sealed by its complete census. Original H authority stays outside that directory, and its complete actual request must equal the precise reviewed intent. The per-child limit remains 120 seconds; the native and independent pure outer requests retain 7,200 seconds, CPU 100 and 8 GiB.

Actual native and independent pure results, when available, are separate execution evidence. This document neither substitutes for them nor changes any source or numerical assertion.

## Preserved first external correction

The first external correction remains at `docs/native-rankn-cumextrema157-record-scope.md`, 4,337 bytes, SHA256 `792daabbb4330b4428cb10617b5be1881ec1c23e1aaf33a7f653f39ee4ff67c4`. Its phrase “in addition to the 139 protocol refusals” was incorrect. This revision supersedes that sentence while preserving the original file and its provenance record. The source code, actual SOURCE result, reference cases and all execution assertions are unchanged.
