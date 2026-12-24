# HeptaTorch HIA continuation — current verified state

Branch: `hia/continuation-20261215`. This checkpoint includes the implementation at [04f7bce](https://github.com/TrillionniumFoundation/HeptaTorch/commit/04f7bce64a3bdfad01ca957a1d6676ceb90234ae) and the completed executions below. Job states are observations at this checkpoint; later runs must be read independently.

## Completed actual executions

| Work | Actual execution | Result and scope |
| --- | --- | --- |
| Signal JSON boundary and process supervision | [run 51622403228](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51622403228), job 159561233746 | All 13 original process controls and all 6 JSON boundary controls passed. The original complete stopped reader passed. |
| Four-family report contract repair | [run 51620409219](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51620409219), SOURCE job 159554545797 | Complete expanded client and all four reference SOURCE checks passed; 3 whole report writes and 3 report-boundary refusals passed. Its native sibling is a separate execution. |
| Lazy classifier equivalence | [run 51618057851](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51618057851), job 159546672560 | Original and candidate 400-result bodies are identical: 681,678 bytes. Original138, current254 and refusal8 remain; 14 parser boundary controls also passed. |
| Integrated lazy classifier joint SOURCE | [run 51622403185](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51622403185), job 159561233294 | All original joint SOURCE controls, source70/client14 and complete independent stopped readback passed; original apply exited successfully in 202.30692815 seconds under its unchanged 600-second limit. |
| Public dtype conversion SOURCE | [run 51615573375](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51615573375), job 159538302541 | All 1,337 SOURCE cases passed, with 7 and 10 mutation refusals. Actual dtype conversion reference/native observations are being added separately. |

The SOURCE13 defect was the stored `signal.SIGSTOP` enum becoming an ordinary integer after JSON readback. The successor records `int(signal.SIGSTOP)`; the actual signal call, strict save/type predicate, original thirteen controls and supervisors retain their original behavior. The previous 12-pass/ordinal7-failure report remains preserved. In the new run, the wrong-starttime signal was refused, and its actual owned parent and child were stopped by the original cleanup.

Root received the complete 501,707-byte new SOURCE13 report, every original control result and the complete 6-control boundary report. The 2,021,919-byte complete stopped-reader result was independently produced and checked in the job; its console record is an index. Its original JSON index is retained verbatim, including exact nanosecond integer tokens. See [actual SOURCE13 finding](../continuation/actual_collector_terminal_recovery_v1/actual-results-v397/signal-json/root-complete-finding.json).

The four-family repairs normalize the recorded AST callable signature at the JSON boundary for arithmetic and scalar readers and use the existing 64 MiB report-specific writer for comparison. Numerical paths and original input populations remain. See [actual SOURCE result](../continuation/actual_collector_terminal_recovery_v1/actual-results-v396/family-source/root-complete-finding.json).

The lazy parser has now been connected to the entire joint SOURCE composition and its independent full readback. The original core application and all expected HIA/client bytes are unchanged. The integrated input retains all original 119 runtime dependencies, all 400 controls, the original recovery2040/apply600 deadlines and the single 2 MiB console bound. The actual integrated execution has now passed. Root received 17 complete original output bodies and retained the exact original indexes for two larger bodies that were fully checked inside the job. This is separate from the earlier complete equivalence result; a performance speedup is not inferred. See [integrated actual finding](../continuation/actual_collector_terminal_recovery_v1/actual-results-v398/lazy-integrated/root-complete-finding.json). See [integrated input and caller](../continuation/joint_classifier_lazy_parse_v1/integrated-source-workflow-v1/READY.json).

## Actual executions still being followed

| Run / job | Work | Last observed state |
| --- | --- | --- |
| 51619506664 / 159551526784 | Canonical Bool clone correction: original reference24, three cold images, direct and public readbacks | Native execution step in progress |
| 51620409219 / 159554545516 | Four repaired families: two HIA cold images and four independent reference/native readbacks | Native execution step in progress |
| 51627470103 / 159578245088 | Public dtype.to: original SOURCE, three cold images, reference168 and both public dtype gates | Queued |

## Current implementation work

The Heaviside implementation and its exact I64 opcode147 Owner classifier were published in [3b6052c](https://github.com/TrillionniumFoundation/HeptaTorch/commit/3b6052c063c74a4fa3baa6d6bc60f6b3736c513a). The first actual SOURCE and native jobs, 159576194088 and 159576194771 in [run 51626862786](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51626862786), both stopped while Python compiled `workflow_support.py`: the return expression at line 689 had an unclosed parenthesis. They reached neither the SOURCE phase nor HIA compilation. Both complete original terminals and stderr bodies are preserved in the [actual failure finding](../continuation/actual_collector_terminal_recovery_v1/actual-results-v399/heaviside-syntax/root-complete-finding.json). The active repair closes this expression, rebinds all affected immutable inputs and adds actual compilation of every runtime Python file before entry. The earlier hosted review is source/interface evidence, not CPython execution.


The Heaviside pipeline exposed a concrete Owner issue: successful opcode147 metadata queries commit the trial and replace the Owner pointer, while the original recovery checks require the prior pointer and complete Owner bytes. The published HIA successor admits only exact version1/query2-or3 records for I64 leaf tensors without gradient/history. It still executes the entire original entry and compares every old/trial byte before preserving the original Owner. Other147 queries and HTINSP01/query6 remain outside that successor.

The dtype.to pipeline adds a fixed 42-input by 4-dtype comparison: 168 public calls, 42 identity paths and 126 conversions. Each metadata dispatch and conversion dispatch retains its own Owner observations. Two out-of-range/nonfinite float-to-I64 observations remain separately identified. The complete caller was published in [04f7bce](https://github.com/TrillionniumFoundation/HeptaTorch/commit/04f7bce64a3bdfad01ca957a1d6676ceb90234ae). Root verified all 284 runtime files, 43 complete protected functions and complete input field derivations. Owner-only differences are collected across all 168 observations before the strict final gate; other numerical, format or transport errors can stop an individual image. Candidate B still executes if candidate A fails. No metadata Owner success has been presumed. A separate HIA successor is adding exact dtype0/1/2/4 query2 and HTINSP01/query6 classification while preserving the entire ENTRY and old/trial byte comparison, original canonical Bool source correction and all fixed tests.

The public backward review found that `retain_graph=None` is rejected before reaching HIA. The independent successor will normalize it according to the supported `create_graph=False` path and exercise implicit/explicit seeds, accumulation, graph release and saved-version refusals against the fixed Torch reference.

## Full acceptance and source scope

The freshly read [full target ledger](../compatibility/full-acceptance.json) remains **HOLD**. The [complete-contract registry](../tools/acceptance_contracts.py) is empty: **0/2,590 native declarations, 0/688 derivative declarations and 0/17 complete subsystem contracts** are formally accepted. These counts measure complete contracts, not the amount of implemented HIA code or passing finite observations.

The existing joint runtime contains 4,211 aggregate functions across the original 52-unit build graph. SOURCE completion, native image construction and finite numerical comparisons are recorded independently. Full PyTorch completion requires the remaining complete-contract implementation and validation described in [full-contract qualification](full-contract-qualification.md).

## Recovery and evidence

Restore the self-contained [v89 bundle](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v89/recovery-bundle.json), then merge the ordered v90–v95 overlays from the adjacent recovery directories. The newest [v95 overlay](../continuation/actual_collector_terminal_recovery_v1/root-hosted-recovery-v95/overlay.json) retains this checkpoint and the current registered jobs. Preserve longer live stop lists when restoring.

At this checkpoint, 156 legacy run-log budgets and 52 registered job-log budgets are closed. A durable intent prevents another log GET even if transport was interrupted. Complete original terminals, reports and exact integer lexemes remain retained. Indexed output bodies are identified as indexed, and pending jobs do not supply execution results.

Earlier evidence and prior checkpoint observations remain available in the [preceding document snapshot](https://github.com/TrillionniumFoundation/HeptaTorch/blob/06a897d870c22f64af67b48759b0b4dc9fbe7c91/docs/active-continuation-status.md) and the [historical audit](current-audit.md).
