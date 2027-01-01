# Finite HIA where Tensor-scalar promotion candidate

This source increment changes only `u1524_rankn_where_promoted_dtype` in unit12. Public binary command200 previously refused mixed Float/Double operands when the Float Tensor has nonzero rank and the Double Tensor is zero-dimensional. The new HIA branch accepts the result dtype0 already selected by the unchanged `half_mul_result_dtype` helper and passes that result dtype to the unchanged conversion path.

The other mixed Float/Double rank combinations retain dtype4. The same pair guard, shape/stride/descriptor checks, error paths and AD refusal remain. This concerns two Tensor operands. It does not implement Python Scalar overloads, the complete where schema, or where backward.

## Exact source

Parent runtime: 15,674,964 bytes, SHA256 `6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd`.
Candidate: 15,675,098 bytes, SHA256 `0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0`.

Both contain4483 functions. Blocks, all signatures, call edges, exports, module DAG and63 other units are unchanged. Unit12 instructions7401→7404; full runtime210013→210016. The original14 limits remain exact. The full before/after function, full before/after unit12, manifest, PROFILE and ENTRY are included. ENTRY differs only in its expected PROFILE pin; invocation requires an explicit package path. No production default, registry or reference is updated by these files.

The parent package comes from `tools/current_runtime/sgd_empty_zero_stride_public_v1/package-propagation-v1/`. To apply its complete source tree:

```sh
python3 controls/APPLY_WHERE_CANDIDATE.py --baseline-root PARENT/source82/tools/current_runtime/source --output NEW_SOURCE --builder controls/ORIGINAL_BUILDER.py
```

For a complete113-input candidate package, copy the exact parent package to a new directory, replace its runtime, manifest and unit12 with the application outputs, then install candidate/PROFILE.json and candidate/ENTRY.py at that new package root. Invoke `python3 candidate/ENTRY.py --package NEW_PACKAGE check` according to ENTRY's actual argument contract. The full113 recovery controller and actual report show the complete binding and both cross-profile rejections; its only changes from the previously frozen derivation controller are its two physical input paths. It is an execution record for the named new recovery directory, not a portable native runner.

## Actual source evidence now in Git custody

A fresh execution after the primary executor reset passed the unchanged original builder on all64 units and full runtime, with complete forward/inverse source equality. A second fresh execution passed the complete113 package checks, kept107 of110 source members and both original helpers unchanged, and rejected old ENTRY/new PROFILE and new ENTRY/old PROFILE. Both complete JSON reports are archived under actual/recovery-v1. No model/compiler/linker/native execution occurs in those checks.

The PROFILE preserves the original source-application report pin observed before reset. That original report's raw body was lost. The fresh report is a separately identified execution and is not substituted at the old pin.

## Numerical custody boundary and executable population

Before the reset, actual original-VM runs passed all22 public cases,13 invalid/AD/version/descriptor guards,256 unchanged-cast comparisons and2 semantic mutants against actual fixed PyTorch2.15.0+cpu. The complete original report bodies, per-case traces and state carriers were lost before Git archival. history/OBSERVED_EXECUTIONS_AND_CUSTODY_LOSS.json records the observed terminal outcomes and exact old report pins without reconstructing or claiming custody of those bodies. Historical harness failures and the case00 instruction-count metadata correction remain recorded.

The fixed22-case/256-word input, original VM, original builder and frozen executable controllers are included. These cover inverse operands; zero-rank pairs; dimensioned Float/Double promotion; empty, broadcast, transposed, offset, zero and maximum-positive-stride cases; signed zero, overflow and NaN conversion; existing unsupported dtype pairs; invalid metadata and first traps; input storage/version preservation; and unchanged HIA AD refusal. The Torch reference also observes both gradient dtypes, but adds no HIA backward support. A new reference site and separately labeled cohort are being prepared, with each completed case to be archived immediately.

Per-case VM budgets are90 CPU seconds/120 alarm seconds/2GiB address space/20M steps/nice19. There is no90-second whole22-batch claim. The existing4GiB/600-second native gate remains unchanged. Linux limit readbacks are not treated as proof of hard enforcement, and these source checks confer no cgroup/native/whole SOURCE/Core/Owner transaction or full PyTorch qualification. The fixed2590 schema,688 derivative and17 subsystem inventories remain open.
