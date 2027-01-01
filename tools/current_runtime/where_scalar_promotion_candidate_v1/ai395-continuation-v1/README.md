# Complete fixed where cohort: ai395 continuation

This continuation completes the fixed source-VM evidence for the existing HIA candidate `u1524_rankn_where_promoted_dtype`. It adds no new HIA changes. The baseline runtime is `6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd` (15,674,964 bytes); the candidate is `0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0` (15,675,098 bytes). The original source increment is recorded in source-core ledger `1a0574a4ef46f4a4ca191bc4a4a794b4c3cd6386`.

## Actual result and the remaining semantic boundary

All 22 fixed Tensor/Tensor public-command cases now have complete successful checker results. Their outcome is deliberately more precise than “all PyTorch where inputs work”:

| Fixed cases | Candidate behavior | Actual comparison |
|---|---|---|
| 0–11 | The original status-2 mixed-dimension rejection becomes a successful Float result. | All result bits, dtype, geometry, storage size, input intervals and versions match the fixed Torch reference. |
| 12–17 | Six pre-existing successful cases remain successful. | Original and candidate response, final state, first trap, and complete return/store/call/block trace are equal; result values match Torch. |
| 18–19 | Mixed Bool/Float and Half/Float remain rejected with status 2. | The prior HIA refusal is preserved even though Torch returns values. These remain unimplemented acceptance domains. |
| 20 | Incompatible broadcasting still rejects with status 2. | Torch raises. This newly admitted promotion path has different internal execution and is not claimed to preserve the old full trace. |
| 21 | A non-Bool condition still rejects with status 7. | Torch raises; the prior HIA response, final state and complete trace are preserved. |

The 12 repaired cases cover both operand orders, rank-zero Double Tensor operands, broadcasting, transpose/non-contiguous inputs, empty inputs, rank 5, non-dense offsets, zero strides, a large unused singleton stride, negative zero, overflow and a signaling-NaN input. The retained cases cover rank-zero/rank-zero, both nonzero-dimensional mixed Float/Double, reversed Float-scalar/Double-vector, same Float, and Int64/Float inputs. All 22 fixtures encode **Tensor operands**. The independent Python-scalar observation in the oracle is reference-only and is not a public-200 implementation claim.

All 13 original guard cases passed complete old/candidate response, state, first-trap and return/store/call/block trace comparison. These include record version/action/reserved fields, unknown handles, truncated records, signed stride, invalid dtype, a public-202 requires-grad input, corrupt operation kind and truncated descriptor state. All refuse before reaching the changed promotion function.

The original production `half_mul_cast` ran on all 256 fixed source words on each side: **512 observations**, all exactly equal to the already-frozen Torch bytes. Both source mutants were detected: constant-Double targeting and the original refusal. The AD guard remains a refusal; this increment does not implement HIA where backward. The two actual Torch backward observations remain separate reference evidence.

## Actual new processes

The only new model executions are cases 15–21 and the original complete controls process. Historical successful cases 0–14 were read whole from their frozen reports and were not re-executed.

| Process | Durable H job | Model CPU seconds | Model wall seconds | Terminal |
|---|---|---:|---:|---|
| 15 | 1a2cfaa96dc-17916-334 | 4.415519 | 4.416159 | 0; both EOF; group absent |
| 16 | 1a2cfaabdd4-17916-337 | 4.382583 | 4.382934 | 0; both EOF; group absent |
| 17 | 1a2cfade733-17916-369 | 5.316802 | 5.317346 | 0; both EOF; group absent |
| 18 | 1a2cfadee5e-17916-36c | 2.723179 | 2.723816 | 0; both EOF; group absent |
| 19 | 1a2cfafcc14-17916-382 | 2.623749 | 2.624293 | 0; both EOF; group absent |
| 20 | 1a2cfafe606-17916-384 | 2.099404 | 2.100071 | 0; both EOF; group absent |
| 21 | 1a2cfb0e1c9-17916-392 | 1.593919 | 1.594789 | 0; both EOF; group absent |
| controls | 1a2cfb0e7de-17916-393 | 7.676248 | 7.678137 | 0; both EOF; group absent |

Host: `ai395`, executable `/usr/bin/python3` (3.14.4). Each model retains the original 90 CPU seconds, 120-second alarm, 2 GiB address-space limit, nice 19 and 20,000,000-step VM bound. The unchanged RUN_ONE controller retains its 150-second process timeout and original kill/drain cleanup. The 175-second H service request includes launcher/cleanup time and is not a larger model budget. At most two model children ran concurrently.

Observed process CPU and wall values passed their original gates. Limit readback and a successful bounded run are not asserted to prove hard resource enforcement or cgroup qualification. Full H launch, terminal and exact stdout/stderr hex responses are preserved in `actual/COMPLETE_MODEL_PROCESS_PROTOCOLS.json`; complete original child REQUEST/TERMINAL/stdout/stderr files are inside each carrier.

## Complete source application and portability

A new, separately identified ai395 source root was restored at `/tmp/heptatorch-where-ai395-continuation-cp166-v1`. The read-only parent package at `/tmp/heptatorch-empty-gradient-remote-cp166-v1/parent-package` was whole-byte checked before and after use. Its historical inode identity was not inherited.

Only two controller literals changed: the baseline absolute path, and the dependent checker byte-count/SHA pin. `CONTROLS_PORTABILITY_RELATION.json` contains both full old and new bodies and exact forward/inverse edits. The VM, fixture population, oracle, RUN_ONE, APPLY and case sealer are unchanged.

The original APPLY and builder executed successfully on all 64 units. All 4,483 function bodies were checked, with 4,482 unchanged; 63 units are unchanged. Only unit 12 differs, from 6,211 to 6,214 instructions. Whole-function, whole-unit and whole-runtime inverse checks passed. All original ABI/call/export relations and all 14 source/native limits remain unchanged. This is a source-building result; no native compiler or linker ran in this continuation.

The exact 753,960-byte stdin used for restoration is `controls/EXACT_RESTORATION_STDIN.json`. It binds all 15 source/control/reference/carrier bodies and the exact parent pins. `controls/PREPARE_REMOTE_ROOT.py` consumes that input, verifies every body and Python AST, restores the old complete case00 carrier and copies only the fixed report and state fixture needed by the guard controller. It rejects an already-existing target directory. The report records all new physical identities. A future execution at a new physical root requires an explicit complete path/pin relation; the completed directory must not be silently reused as a new run.

## Original evidence custody

Eight complete ZIP carriers contain **517 original files / 14,665,507 member bytes**. Their combined ZIP size is **2,649,065 bytes**. The 19 PART JSON files preserve every ZIP byte with whole-archive and per-part pins. The 8 INDEX and 8 REPORT files complete the 35-file original transport set.

The actual ai395 sealers read every original member and every inner gzip body, verified full decoded hashes and original 64 MiB/24 MiB evidence caps, rebound REQUEST/STDOUT/report/TERMINAL roles, and checked the complete ZIP members and CRCs. They did not rerun any model. The controls sealer is derived from the unchanged original case sealer with a complete ten-edit forward/inverse relation.

The page exporter created 93 exact segments of at most 60,000 bytes; already-held REPORT bodies supplied 14 segments, and 79 additional segments were read from H with exact versions and EOF. All original strings were reassembled without JSON reserialization, preserving large integer physical identity fields. All 35 transport bodies were stored as Git blobs and wholly read back; each complete ZIP was independently reassembled and hash-checked in V8. Readback manifests retain all original and new identities.

`actual/COMPLETE_CUSTODY_PROCESS_PROTOCOLS.json` records all eight actual sealer processes and the single exporter job. The exporter initially reported launch_unknown; its original durable identity was reconciled to successful completion, with no relaunch.

## Aggregate evidence audit

`controls/AUDIT_COMPLETE22_AND_CONTROLS.js` is a self-contained pure JavaScript function expression. Give it a synchronous reader that returns the complete UTF-8 body of a requested Git blob. It pins all 86 inputs (7,042,501 bytes), verifies original and candidate whole source relations, losslessly handles JSON integers beyond the JavaScript safe-integer range, checks the complete case/control/report/part/process bindings, and reassembles all new ZIP carriers. It executed in functions V8, passed **9,450 assertions**, and took 14.126 seconds. Its result is `actual/COMPLETE22_AND_CONTROLS_REVIEW.json`.

The first aggregate checker incorrectly required equality of the separate instruction-step counters as part of the trace comparison. The unchanged original VM’s full observation body contains returns, stores, call and block counts, and first trap; it does not contain those separate counters. Cases 12–15 take exactly three extra arithmetic/Boolean instructions and retain identical complete observation bodies. Version 2 explicitly requires the exact +3 difference for those four cases and zero difference for other retained cases. Both the original failed audit and its code are preserved, along with the full forward/inverse audit correction. No model, fixture, HIA, resource limit or previously successful evidence was changed to repair the aggregate checker.

## Preserved history and qualification

The initial partial ledger `72b2a68bd15d8f8c6d39387dc0be30d2c94a7a1e` and later partial ledger `e28593eb0f3c849cd30a677f5465a4e20fa999b9` remain unchanged. The earlier case03 failure and case15 SIGKILL remain failures under their original execution identities. The new complete cohort is the union of fixed historical successes and new ai395 successes, not a rewritten historical batch.

Torch was not imported or reinstalled. Oracle `239f0a9858aaf9a3b458b5fe536e65fed3d81ebb` remains the exact previously executed PyTorch 2.15.0+cpu reference; its distinct recovered installation and authorized site cleanup remain documented in ledgers `3034696b8ebebe6f28843baa336ee181165d036f` and `ef7e729d07e55b576441975f50e3cfd481e4d343`.

This package grants only the stated finite original-HIA source-VM result. It grants no native/fresh65, application, outer-entry/Owner transaction, Core, full SOURCE, HIA where AD, Python-scalar frontend or complete PyTorch qualification. Registry and production defaults are unchanged. Main/ref installation remains the root agent’s action.
