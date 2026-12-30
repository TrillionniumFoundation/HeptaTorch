# Small-integer logical_not: production HIA repair and complete local checks

This checkpoint fixes the existing HIA opcode 60026 path for dtype codes 9 through 12. The old unary path reused mixed-comparison admission, which rejected these integer dtypes, and reused a value conversion that was unsuitable for them. Two production functions now admit those validated integer descriptors and compute their Boolean zero test directly. The public command still supplies the same validated node as both operands. The shared mixed-comparison contract is unchanged.

`rankn_logical_not_common_tensor` retains the complete existing geometry, allocation, Bool descriptor, fill, publication, and failure suffix. `rankn_logical_not_value` retains the complete existing fallback for all other dtypes. The complete caller census has one production caller for each changed function. Changes total 21 instructions and 4 blocks; no new function is added. The full candidate has 4,470 functions, 44,363 blocks, and 211,338 instructions across the original 64 units.

## Executed local verification

The complete original 64-unit / 14-limit source, SSA, CFG, ABI and call-graph checks passed locally. Root independently read both complete function transformations in both directions and compared all 110 candidate members against the actual unified baseline. Exactly three files differ: the full runtime, unit `scan3920v1_08.hepta`, and its manifest identity. All other 107 members are byte-identical; the three changed full files also reverse exactly to the original bytes.

The unchanged local semantic checker completed all 49 interpreted HIA bodies, 968 admission and sticky-error cases, 70,238 integer values, 104 complete layout/offset/fill cases, 180 original protocol controls, 19 failure cases, and 19 meaningful mutated implementations, all of which were rejected as intended. It also covers 336 legacy scalar boundaries and 24 raw upper-bit checks. An independent complete layout relation check passed all 80 old-I64 to new-integer layout relations. The three original alarm terminations and all 185 original process files are preserved. Completion was recorded in bounded continuation stages; failed runs are not relabeled as passes.

## Remaining actual integration

This is a source candidate with completed local checks. It has not received a new H-host materialization, cold65 image, machine/stack result, actual Torch/native comparison, full SOURCE admission, or complete Owner qualification. The original 731-case numerical plan is preserved unchanged; the additional 244 cases are kept as a separate, unexecuted extension. Neither Python client currently exposes a logical_not callable. Those API and execution steps remain explicit blockers.

The image limit remains 16 MiB. The prior image had 4,096 bytes of headroom; the candidate image size must be measured by the original build and may not be inferred from the instruction delta. The package includes the complete changed unit, manifest, restoration code, original inverses, original failures and successful local results under `tools/current_runtime/r54_logical_not_smallint_v1`.
