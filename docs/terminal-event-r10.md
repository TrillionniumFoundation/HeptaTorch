# R10: retain complete terminal event history

This increment fixes a runtime failure exposed by the integrated training, retained-gradient, and view tests. The runtime now preserves the complete request-event list in the terminal history object that it saves for independent readback.

## Runtime correction

`Runtime._event_history` previously obtained the event list with:

```python
events = proof.pop("complete_request_events")
```

That operation removed the list from the object subsequently saved by `Runtime._save`. The independent reader reconstructs and checks the complete object, including its request events, so the saved object could not match the original journal.

The corrected statement is:

```python
events = proof["complete_request_events"]
```

The repair changes one statement in the actual R9 public runtime. The journal implementation, the save routine, and the three strict readback consumers retain their original behavior. The correction preserves the existing numerical command stream and the HIA source and native image declarations.

## Reproducible source regression

The dedicated regression imports the actual journal and extracts the production event-history method. Its eight scenarios cover empty and nonempty histories, live and closed journals, growing histories, stale identity rejection, unfinished request rejection, and a request that becomes complete after an earlier pending observation.

The regression requires 33 complete-history reads and the three original rejection paths. It also checks the original producer so that a test which ceases to reproduce the destructive read fails. Its workflow is `.github/workflows/hia-terminal-event-readback-source.yml`; the complete fixed inputs and original/candidate source bytes are under `continuation/terminal_event_readback_v1/r9-producer-fix-v1/`.

The source regression and the separate process-identity diagnostic were published in commit [b8aeb249](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b8aeb249d1d2e553ab3e625c46671cf90ae64e45). Actual CPython results belong to their corresponding workflow executions.

## Installation and execution integration

The repaired runtime has Git blob `49f9113ece098da52cabaa15c5c8dd61de3b093d` and SHA-256 `09527f7bc985d8b6b9ca862d332d9bbbe98c4249f10a82845e030c474c1438b2`. The public installation contract has Git blob `2c766e05cc3acdfd46c531eef94b37b1d0886626`.

The installation checker verifies the complete one-statement repair before applying the existing permutation and scalar reconstruction checks. It binds the old and new complete source, the exact edit position, and the fixed producer component. The public contract has 71 basis entries; the new entry is the complete event-history producer repair.

The execution contracts and workflows follow these new source identities. Their fixed test populations and numerical comparisons remain unchanged. The source/native snapshot remains commit `1ebef4628e0cc59b9d06803c79077cc79edc4188`.

The retained JavaScript source transformations pass 224 core checks and 109 public-contract checks. Eight deliberately invalid, independently rehashed inputs are rejected, including a missing repair component, the old runtime source, a mismatched source generation, and an attempted widening of the permutation domain. The complete returns, input manifests, inverse checks, and independent reviews are retained under `continuation/terminal_event_readback_v1/`.

## Actual execution and next blockers

The R8 combined execution exposed the terminal-history failure at the training, retained-root, and view stages. Its complete logs and outcome are retained under `continuation/view_audit_scratch_v1/actual-r8-49c0dc2/combined-native/`.

The R9 scalar native run [51020616478](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51020616478) at commit `733e7584fff786672a54113f47311aba4a550fc0` completed successfully. That run executes the retained scalar baseline at that revision. Qualification of the newer R9 public permutation installation and the repaired R10 installation still requires their own combined numerical execution and complete readback.

A separate reference-child process-identity failure remains under investigation. The diagnostic candidate preserves the original complete predicate and records the exact initial, expected, receipt, and actual process objects when that predicate fails. A controlled source regression alone cannot establish the cause of the actual pinned-wheel failure.

The remaining full rewrite work continues under [the acceptance ledger](../compatibility/full-acceptance.json), covering 2,590 frozen native declarations, 688 derivative declarations, and 17 subsystem contracts. Full PyTorch completion remains false.
