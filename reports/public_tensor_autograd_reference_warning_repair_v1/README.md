# Exact local reference-gradient warning repair

This is a source-only repair of the complete Autograd3777 reference failure in run 50575879141, job 156058074818, at source head 09dd262bf2e7c52c9fb3df3b7fc08a27fa782ffb. The complete original 2,238,281-byte job log remains unchanged. The mathematical observer printed PASS_FINITE_PUBLIC_AUTOGRAD_PINNED_REFERENCE, then the original custodian rejected its nonempty stderr. Overall reference qualification remains failed for that original run.

The original default warning filter printed one UserWarning at reference.py line 187. The immutable fixture has three deliberate reads of unretained tracked matmul results, m, y and third. Those three planned reads must not be reported as three warnings observed in the old run.

## Scope and actual source evidence

The main3777 before-images are unchanged at the getw repair publication 69a36806d984afb22053d86cbfe52406cd871af7. The main3908 before-images are the complete final neg after-images published at 536caffa5d1ca10e1e19f432e3444b4488d64042, whose 23-file production roster is 47c424aa9a42571e91642c2289d96bd4dd7b9a93. The abs extension is outside this repair.

The complete pinned PyTorch files at commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e were read and are preserved here: aten/src/ATen/templates/TensorBody.h, c10/util/Exception.h, and torch/csrc/Exceptions.cpp. The exact grad implementation reads impl_->grad(), emits TORCH_WARN when the tensor is non-leaf, unretained and has no defined gradient, and returns the original gradient. TORCH_WARN is separate from TORCH_WARN_ONCE. The Python bridge uses PyErr_WarnEx with stack level 1 and appends the original C++ location to the warning message. The full warning text is pinned to the actual old log and this fixed wheel.

## Production change

Each explicit fixture grad action still reads the real Tensor.grad exactly once and keeps the original None, value, identity and lifecycle assertions. Only that one property access is wrapped by local warnings.catch_warnings(record=True), with an always filter inside the context.

The complete record includes public is_leaf/requires_grad/retains_grad, the original TensorImpl identity, actual return state, exact Python callsite and every warning's category, message type, full message, filename, line number, line, file and source. The filters object, its complete entries and showwarning are checked after restoration. Admission allows exactly one fixed UserWarning only for an expected-None, non-leaf, tracked, unretained target; all other reads require zero warnings. Unexpected text, category, source location, count or return state fails. No global warning suppression is added.

The pure reference reader rechecks the full warning record and connects the target identity/state to its preceding complete Tensor capture and intervening retain_grad actions. The original custodian still requires stderr == b''; all eleven original custody predicates and the original 300-second supervisor remain unchanged.

Main3777 retains all 32 cases, 408 actions and 220 captures, with 77 explicit grad actions. Main3908 retains all 40 neg-era cases, 508 actions and 277 captures, with 95 explicit grad actions. Both full fixture files, every original numerical/zero-sign assertion, Owner/lifecycle behavior, HIA, native inputs, process budgets and retained-gradient semantics remain unchanged.

## Reversible source delivery

The 15 production paths consist of seven files for each existing reference branch plus one short source-control workflow. The existing two full workflows keep their complete step lists. Their only changes are the source pin map and a source-control command before the existing source/native work. The complete 37 coordinate edits and all whole before/after identities are retained.

The new warning_controls.py uses isolated CPython3.12 -I -S -B and compiles the exact production observer/reader AST nodes with original filenames and line numbers. It contains 20 explicit non-Torch boundary controls per branch: actual returned-object preservation, deliberate warning admission, missing/unrelated/wrong-category/wrong-text/multiple/wrong-site refusal, reader provenance mutations, repeated local captures under an outer filter, and preservation of the primary property exception. These controls have not run in this hosted source review. The separate small workflow and both existing full workflows will execute them after Root publication.

## Completed source validation and replay

The source generator completed 447 checks. The independent source/interface review completed 628 checks, including full pinned upstream warning behavior, all original fixture actions and exact current dependency joins. A fresh remote replay read 47 complete immutable blobs totaling 25,870,364 bytes and completed 253 additional checks. The entire 846,660-byte generation result and 63,420-byte review result were reproduced byte-for-byte. All 15 complete generated production files matched their frozen remote contents; all 12 existing before-images are recoverable by their exact inverse edits and Git identities.

The replay entry is replayReferenceWarningRepair(packet, readBlobRawString). Evaluate the complete replay.js as a function expression, pass the complete replay-input.json, and provide a read-only callback returning the whole UTF-8 Git blob. The loader validates complete SHA256/Git identities, performs only JavaScript source reconstruction/review, compares the entire expected results, and reads back every frozen production file. It does not execute Python, Torch, HIA, any workflow, or archived code.

## Qualification boundary

No new Python source controls, Torch process, native process, artifact decoder, branch/ref write, or workflow dispatch was performed here. No new reference PASS is claimed. Native peer review of the narrow warning helper was requested but is not a prerequisite or a claimed completed result in this delivery. Root is the only publisher; actual execution and its full reports remain the next qualification step.
