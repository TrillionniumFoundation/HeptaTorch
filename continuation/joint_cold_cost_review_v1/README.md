# Complete SOURCE experiment for local parser reuse

This independent package tests one precise reduction in repeated parsing. It does not replace the deployed joint SOURCE, two-cold or truth79 programs. Its new ARM workflow first runs the unchanged original complete SOURCE entry, then compares both complete verifier implementations on that job's physical source and output files.

## Concrete change

The original calculation parses four standalone aggregate sources once each. Its seven replacement routes then parse the same complete aggregate objects again: five I64 routes, one Bool-clone route and one geometry route. Those seven repeated calls process **102,141,164 bytes per calculate invocation**.

Exactly two literals change inside calculate. The candidate retains each first parser result with the immutable raw bytes object, then checks that a later route still refers to that exact bytes object before reusing the result. All bytes outside calculate are unchanged. The cache lasts for one call; it is neither global nor persistent.

Parser results contain mutable dictionaries, lists, tuples and sets. The current calculation reads them without mutation. The independent replay additionally deep-copies all four first results and compares their complete nested structures after the entire verifier and all controls finish. Keeping the structures alive may increase peak memory; neither memory use nor speedup has been measured.

## Actual verification

The comparison input fixes 111 complete files and 54 complete Python programs. The original and candidate use separate modules, the same original70, parent14, candidate70 and derived14, and independent Custody instances. The complete verify_candidate function runs twice. The candidate's inherited command-line main is not used.

The control compares all seven returned slots with type-sensitive equality, including every raw source and client byte. Both full verifier reports must be byte-identical and equal every field of the original same-job SOURCE report. All five original family SOURCE controls run unchanged in both versions.

Every original Custody.read is delegated unchanged and recorded in order, with expected identity, byte limit, whole returned identity and all nine physical fields. The parser observer is restricted to the original builder, the actual calculate code object and exact original call-site lines. It requires four first parses in each version, seven repeated route parses only in the original, complete first-result equality and no mutation after all controls. Observation hooks are restored in finally.

## One ARM workflow

The entry is .github/workflows/hia-joint-cold-parse-cache-source.yml, with one ubuntu-24.04-arm job named joint-source. It retains the original current and retained checkout roots, ten public context fields, and evidence-scope convention.

The original SOURCE execution step remains byte-for-byte identical: recovery keeps its 2040-second deadline, apply keeps 600 seconds and the execution step keeps 80 minutes. The added comparison uses the original ProcessTree supervisor with a separate fixed 2040-second limit and a 40-minute step. The new overall job budget is 130 minutes for both stages, checkout and retention. No original deadline increases.

The workflow fixes 126 files and 65 Python programs, with exactly 128 current sparse paths and the unchanged 68 retained carrier paths. It contains the entire original 119-file SOURCE closure and the independent 111-file comparison closure.

After the child stops, the parent reads every complete comparison output, reconstructs all seven return-manifest slots from the physical source, checks the full I/O trace and nine-field facts, and rereads the original SOURCE admission and both complete process receipts. No compiler, native worker or Torch operation is launched.

## Complete failure retention

One original complete-or-index emitter enforces a shared **2 MiB** console limit. The first four roles are the new small summary, original observation, cached observation and comparison report. The original 19 roles follow in their original relative order; twelve other new roles follow those. Oversized original files remain whole in the artifact; no JSON is truncated and no limit increases.

All original outputs, comparison files, child and parent streams, exits and process-tree receipts are retained by the always-run artifact step, including failures. The seven-file comparison directory is exact: REPORT.json, both complete verifier reports, both observations, seven-return-slots.json and complete-identical-io-trace.json. The parent's stopped replay record and report are saved outside that directory.

## Existing evidence and scope

The original two-cold run 51588453350 / job 159447598041 completed successfully. Its complete builder receipts report 29.221939097000018 and 29.262022555000044 seconds. Root reported 1900 seconds for the encompassing step, with recovery 8.96065 seconds, apply 267.30270 seconds and cold phase 581.98095 seconds. Only the complete builder receipts and cold readback are independently reread by this package; the other timings are explicitly attributed context, not a parser-only profile.

That readback covers 336 files and 172,811,525 bytes. Each cold produces 56 complete products totalling 70,043,060 bytes. From the explicit original readback loops, one read_cold has a conservative byte-read lower bound of 625,795,290 bytes, excluding stable sweeps and other SOURCE verification. All those reads remain unchanged. This measures bytes handled by the reader, not disk traffic or elapsed time.

On the original normal-success path, calculate runs eight times. The truth79 extension adds twenty through ten full read_joint calls, for 28 overall. Applying this candidate to that later pipeline after separate approval would avoid 2,859,952,592 bytes of repeated aggregate parser input. This experiment does not deploy that propagation, remove other parser work, or promise a proportional time reduction.

No timeout or lost evidence is inferred from the long successful run. Existing complete reports fit their caps. The original finally-only report boundary on abrupt parent termination is documented without changing it.

The hosted derivation and independent interface review are complete. Actual CPython comparison, timings, memory use and any benefit remain pending the new Actions run. A passing result grants only complete same-job SOURCE equivalence. It does not compile or execute HIA, import Torch, grant numerical qualification, or transfer the prior cold/truth results.

## Review files

- complete-derivation.json contains both complete calculate bodies, exact forward/inverse edits, unchanged parser helpers and complete workflow/emitter derivations.
- complete-cost-findings.json contains exact byte counts, immutable original evidence identities and complete original call-path functions.
- input.json fixes the comparison closure; workflow-input.json fixes the actual caller and both checkouts.
- review.js and review-entry.json reproduce the bounded hosted whole-file and interface review. That review is explicitly not a CPython or native execution.
- peer-local-parse-reuse-interface-review.json retains the independent source review.
