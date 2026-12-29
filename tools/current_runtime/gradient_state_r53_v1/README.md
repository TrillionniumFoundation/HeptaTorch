# R53 native gradient lifecycle

This package composes exact R51 source82/client28 with the pinned full35 high-rank half implementation, named-view release correction, and strict gradient lifecycle fixes. Tensor arithmetic and gradient storage execute in HIA. Both complete Python clients include the frozen requires-grad setter v2.

## Native qualification

The corrected image is 16,764,928 bytes with SHA-256 `68ff2167998b41e6c3fbe378c8a983f7a8d3ea161f5949035dac35720991bc64`. It was independently rebuilt from all 64 source units and one fresh linker invocation under all original 14 resource limits. Image capacity remains 16,777,216 bytes; no object, native image or prior qualification was reused.

| Actual image and client condition | Matching client | Canonical client |
| --- | ---: | ---: |
| Exact R51 image, setter v2 | 147/160 | 147/160 |
| First native lifecycle candidate | 152/160 | 152/160 |
| Corrected lifecycle image | 160/160 | 160/160 |

The final fixed-population runs recorded 10,994 matching-client frames and 7,512 canonical-client frames, with unchanged inputs and controller exit 0. `tests/gradient_state_r53_v1/qualify.py` independently rechecked all 640 before/after case traces, exact controller/plan identities, the actual cold-built image, the complete client14 hashes, and clean release/audit behavior. Its receipt is `tests/gradient_state_r53_v1/evidence/qualification.json`.

Four additional shared-gradient cases are reported separately. With the same supplemental controller and plan, the first native candidate passed 0/4 at the first disabled-owner audit; the corrected image passed 4/4 for each client. These cases do not change the 160-case population.

## Native changes

`gradient_leaf_state_r53_v1` is a separate structural predicate for rank 5 through 64 leaves with a Boolean requires-grad flag. It retains the original complete geometry, dtype, storage, incarnation, version, owner-count and gradient-binding checks, and the strict zero fields at descriptor offsets 176 and 296. The original active leaf/body/chain and owned Adam leaf validators remain byte-identical.

Lifecycle queries, gradient clearing, row/graph release, dtype/F64/shape audits and shared-gradient owner census use that structural predicate. A disabled leaf can retain its existing bound gradient and public gradient references. Backward still requires an active gradient edge.

Complex opcode 92 enters the existing complete complex graph validator only when its gradient argument is exactly zero. A separate validated scalar-seed path corrects the F64 scalar disabled-backward error contract without admitting backward execution. High-rank Half/BF16 identity backward uses the pinned full35 native implementation.

The client changes preserve the full35 modifications and apply the exact `requires_grad_attribute_r53_v2` setter. Optimizer overlays are composed separately by the integrating profile.

## Fixed source gates

`SOURCE.py` verifies the complete original R51 manifest and all 110 files. It materializes 53 changed complete HIA functions and three explicit helpers, preserves existing function ABIs, and checks the aggregate against all 64 physical units. It checks all original 14 resource limits, the original highest SSA-slot limit of 2047, declaration uniqueness, acyclic module imports and the complete 110-file inverse/readback.

Two exact straight-line call sites are inlined to retain declaration capacity: the MSE opcode-range predicate in `record_body` and the default-dtype word read in `state_header`. The complete original callee bodies and identical accessor semantics are checked during recipe regeneration. No limit is raised.

```sh
python3 -I -S -B SOURCE.py \
  --base-assembly /path/to/exact-r51/candidate \
  --base-index BASE_INDEX.json \
  --output /path/to/fresh-r53-source

python3 -I -S -B ../../../tests/gradient_state_r53_v1/cold.py \
  --source /path/to/fresh-r53-source \
  --toolchain /path/to/original-r51/toolchain \
  --output /path/to/fresh-r53-cold
```

Materialization requires a separate exact input tree without generated cache files. The cold controller records stdout/stderr EOF, exit codes, tool/input/output hashes, stack/image bounds and every candidate file hash before and after the complete build. It does not inherit historical qualification.

`REGENERATE.py --base-assembly ...` reconstructs the complete recipe from pinned original full35/view-release inputs, `edits.py` and setter v2. Normal materialization reads the frozen full-function `PATCH_SPEC.json` directly.

## Test identities and retained evidence

The primary controller is the newly frozen v2 `tests/python_requires_grad_attribute_r53_v2/run.py`, not a reconstruction of lost v1 bytes. Its SHA-256 is `838e4527aa913eb7ea45e63a9e2333f1879b2ba604f4435107653affbc34f813`; its exact 160-case plan SHA-256 is `65f0a0c9ef0c4666e0951755bea6d5e9f3f07567d03310def5680cb16bcb5345`. The original 13 native lifecycle failures are retained and all are closed in the corrected image.

The separate `shared.py` tests two F32/F64 owners at ranks 5/64, disabling one and then both owners, public gradient identity, clearing each binding, public lifetime and final ownership audit. Its original 4/4 failures and corrected 4/4 passes are preserved with raw protocol traces.

Source gate failures, the initial unit25 compiler refusal, single-unit records, both cold-build records and the complete final native build receipt are retained in `tests/gradient_state_r53_v1/evidence/`. The integrating profile preserves the complete before/intermediate/after 160-case runs separately. This finite qualification does not assert full PyTorch compatibility.
