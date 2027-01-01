# Bool/Half with Float: exact where HIA increment

## Implemented source change

The complete candidate runtime is **15,676,105 bytes / SHA256 71017be66341a04c09e3bd58ac9f0c876792432b964eb1bb979990c504bf93bf**. Exactly one production function changes: `u1524_rankn_where_promoted_dtype`.

The previous scalar-promotion function admitted Float/Double and Int64/Float pairs but rejected Bool/Float and Half/Float even when the fixed actual PyTorch observations returned tensors. The new HIA branch admits precisely the additional ordered dtype pairs `(1,0), (0,1), (5,0), (0,5)`. It uses the original `half_mul_result_dtype` and original conversion/layout/fill routines. In particular, a dimensioned Half tensor with a zero-dimensional Float tensor retains a Half result. The original capacity, stride, descriptor, AD and error guards remain.

| Source identity | Runtime bytes | Unit12 bytes | Unit12 assignment instructions | Unit12 blocks |
|---|---:|---:|---:|---:|
| Original 6e6f5e92 | 15,674,964 | 527,641 | 6,211 | 1,190 |
| Previous 0151913f | 15,675,098 | 527,775 | 6,214 | 1,190 |
| This 71017be6 | 15,676,105 | 528,782 | 6,223 | 1,192 |

This increment adds **nine assignment instructions and two blocks** relative to 0151913f; the cumulative change from 6e6f5e92 is twelve assignments. All 4,483 function identities, public signatures, exports, calls and module dependencies are preserved. The other 63 complete source units are unchanged.

`HIA_SOURCE_RELATION.json`, the complete before/after functions and complete new unit, and `CONTROLLER_SOURCE_RELATION.json` contain the exact full forward/inverse relationships. `controls/APPLY_SUCCESSOR.py` applies the complete original-to-candidate function replacement and runs the unchanged original builder over all 64 units.

The source application actually passed on ai395. It retains all original limits:

| Limit | Original value, unchanged |
|---|---:|
| Source / object bytes per unit | 1,048,576 / 1,048,576 |
| Functions / blocks / blocks per function | 256 / 2,560 / 256 |
| Assignment instructions / parameters / results | 8,192 / 16 / 3 |
| Objects | 64 |
| Link request / image bytes | 33,554,432 / 16,777,216 |
| Stack path / stack bytes / reserve | 8,384,512 / 8,388,608 / 4,096 |

## Actual finite public-command results

All **22 original fixed tensor fixtures** were run in the unchanged 7,092-byte source VM against the complete original and candidate runtime bodies. All original condition/operand bytes, shape, strides, offsets, dtype, opcode, and actual fixed Torch observation bodies remain unchanged. Only the candidate expected status/category for cases18 and19 changes from refusal to success. Their historical names ending in `remains_refused` are deliberately preserved as stable fixture identities.

- Cases0–19: all 20 candidate results match the fixed actual Torch dtype, complete logical bytes and output geometry. The original input descriptor, storage and version intervals remain unchanged; result storage/version are independent; dropping the result preserves all inputs.
- Cases18/19: the original and previous implementations returned status2, while the new HIA returns status0 and exact Float bytes `0000803f00002040`. The previous complete refusal reports and their whole historical carrier delivery remain referenced, rather than being reclassified as compatibility successes.
- Case20: the complete original VM record reaches the incompatible-dimension branch of `u1524_rankn_checked_broadcast_shape`, then `where_tensor.shape_error`, returning status2. The fixed Torch observation raises for the same incompatible broadcast dimensions.
- Case21: the complete original VM record reaches the non-Bool condition format guard, returning status7 before promotion. The fixed Torch observation rejects the same condition dtype.

The last two cases establish the corresponding invalid-input reasons under the existing coded HIA ABI. They do not establish Python exception-class/message ABI equivalence.

The original **13 guards, 256 cast observations on each side (512 total), and two source semantic mutants** all actually passed. The guard comparison retains the complete state, response, first trap and the original VM's recorded call counts, block counts, ordered returns and ordered stores. Instruction step counters are separately bounded; they are not misrepresented as unchanged when the source adds instructions.

Each original case retains the original **90 CPU seconds / 120-second alarm / 2 GiB / nice19 / 20,000,000 VM steps**. Actual model CPU for the 22 cases ranges from 1.538745 to 5.385141 seconds. The full original control job used 7.569823 CPU seconds. Original launcher wait, real pipe EOF, zero stderr and process-group absence records are retained for each process.

These are observed finite diagnostic budgets. No claim of hard resource or Linux cgroup admission is made.

## Additional Half tensor / Float zero-dimensional tensor boundary

The original22 corpus covers Half/Float with both operands dimensioned. A separate new boundary keeps original case19's condition and Half input, and changes the Float operand to a rank0 Tensor containing its original second element, exactly 2.5.

The first actual execution used the original 4,483-definition VM input and stopped at `half_mul_cast → round_f16` with the original `KeyError`. Its child exit2, complete first trap, state and all original payloads are retained in `actual/half-scalar-provider-blocker/`.

The provider is an **existing production HIA function in the original complete `rng03.hepta` source unit**, not a Python numerical substitute:

- Complete original unit: 23,515 bytes / 7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865.
- Complete `round_f16`: 3,238 bytes / bfbc7cdfe038b6c70e8fbdf93b7b121c072a571764069391b23964909eec7821.
- The selected function has no calls. Exactly this one original body is added equally to both VM input maps, producing an explicit **4,484-definition test profile**. Unrelated RNG module-private helpers are not merged. Production runtime, source units and limits do not change.

The new public boundary actually passes with that input closure: Half result, shape[2], complete bytes `003c0041`, independent output storage/version and successful output drop/input retention. The original primitive actually returns 16,640 (0x4100) for 2.5. This run used 4.997439 CPU seconds.

This is an exact representable-value boundary expectation derived from the fixed original data. **No new Torch execution is claimed for this additional fixture.** The original22 are not rerun for the provider extension, and their 4,483-definition profile qualification is not silently rewritten.

## Complete original custody and independent readback audit

There are **25 complete archive carriers**: 22 original cases, the full original controls, the failed additional boundary, and the successful additional boundary. They preserve **1,482 original case/process files**, **48,945,985 member bytes**, and **8,415,890 exact ZIP bytes**, represented by **56 complete lossless PART JSON files**.

The actual ai395 sealers whole-read every original member, bind REQUEST/program/STDOUT/REPORT/TERMINAL roles, verify all original inner gzip bodies and ZIP members, and reassemble all parts. The original per-member 64 MiB decoded and 24 MiB stored caps remain.

`AUDIT_COMPLETE_COHORT.v3.js` was then actually run in functions V8 over **158 complete immutable inputs / 14,955,575 bytes**, passing **36,980 assertions**. It independently rechecks complete source inverses, 64-unit/ABI/limit bindings, all original fixtures and observations, actual process terminal/pipe roles, all guards/casts/mutants, both additional boundary outcomes, every original member pin, and the complete base64/ZIP carrier reconstruction. The audit runs no VM, Torch or native program.

The original-member CRC and inner-gzip decoding checks are performed by the frozen actual Python sealers; the V8 audit performs complete carrier and relationship checks. Those distinct responsibilities are recorded explicitly.

The audit uses lossless tags for integers beyond JavaScript's exact numeric range, including the original valid singleton stride 9,223,372,036,854,775,807. An actual aggregate failure caused by different JSON/u64 tag labels is preserved; the corrected checker changes only that representation label and re-passes all inputs without rerunning models.

## Preserved unsuccessful preparation and transport observations

The delivery retains the actual custody launcher syntax failure, the error-trace reader's incorrect return-record schema access and its exact correction, the actual aggregate-tag failure, and the unexecuted provider-v2 preflight rejection. These do not alter any production HIA or successful original model output.

An optional positive-boundary page-export launch returned a controller internal error without a job ID; the bounded durable-inventory lookup did not return a complete inventory. It was neither retried nor declared successful. The already-completed positive sealer's entire original INDEX and PART files were instead read directly, with stable H binary versions, all chunks and exact EOF. Its complete carrier is therefore preserved independently of that optional unobserved export action.

## Rebuilding and scope

For a newly restored exact original6e6 source tree:

```sh
python3 -I -S -B controls/APPLY_SUCCESSOR.py \
  --baseline-root /absolute/path/to/the/frozen-6e6-source \
  --output /absolute/new/candidate-source
```

The original builder, manifest/runtime pins, full source replacement and all original caps are enforced by that entry. Exact actual diagnostic preparation input and source/process protocols are frozen alongside the controls. Model replay uses the recorded source paths and fixed historical control fixture; a different physical installation requires an explicit path-only restoration with the same complete byte pins, not inherited physical identities.

This delivery establishes the recorded finite HIA source semantics and source application. It does **not** grant native/image or whole-machine qualification, complete application execution, outer-entry/Owner transaction admission, Core, full SOURCE, complete PyTorch compatibility, or hard resource admission. A separately built combined profile belongs to its own source and process identity.

Where reverse AD remains refused; the corpus contains Tensor operands, not Python scalar operands. Arbitrary ranks/values/strides across every newly admitted ordered dtype pair are not all covered by these finite observations. Production defaults, registry entries, main/ref state and workflows are unchanged by this subagent's delivery.
