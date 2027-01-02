# PolynomialLR: original HIA implementation, first source-only candidate

This isolated increment adds five HIA functions and two version-3 scheduler modes to exact D7 runtime 240d4341. All rate arithmetic, division, power evaluation, and scheduler counter updates are HIA operations. The compatibility class only manages Python objects, argument encoding, error translation, and complete-result assignment.

## Actual completed source gate

New execution 48601 completed the original complete 113-file load and both original 64-unit checks, the complete forward/inverse relationships, all original ABI checks, and all final input rereads. The original limits remained 10 CPU seconds, 15 worker seconds, 20 outer seconds, 256 MiB, nice19. Observed child CPU was 7.980179 seconds and wall time 8.594755455997074 seconds. Both real pipes reached EOF and the process group was absent.

The candidate runtime is 16,263,282 bytes, SHA256 8be9928bd1fa5383a7f48183b65a0690e018ce3474e2f2c2006ec6fe679de2a6. Its counts are 4,676 functions, 45,398 blocks, 215,552 instructions, and 64 units. The exact PROFILE is 90,867 bytes / cedeeb54a84d328d38ce5a779ab6fdffa6302f37d78aefdd0845c0be39b86bbb.

Four existing LinearLR protocol functions gain only explicit dispatch for PolynomialLR modes 4 and 5. Five new private HIA functions implement exponent classification, power, typed ratio, factor, and rate calculation. Eight original pow providers move byte-for-byte from unit26 to the math unit. Their runtime definitions and ABI remain unchanged. This avoids exceeding the original 256-declaration cap: unit26 remains exactly 256; the math unit has 138 declarations. No cap is raised. All other 4,667 original complete bodies remain identical.

## Rebuilding the complete source

The active portable entry is PREPARE_POLYNOMIAL_COMPLETE113.v1.py. Its arguments are --package <exact restored D7 package>, --entry <the exact D7 ENTRY.py>, --patch <generator-process-v1/result/PATCH.json>, and --output <a fresh absolute directory>. Invoke with Python isolated/no-site/no-bytecode and nice19. The constructor enforces the original source bounds itself. The exact parent PROFILE, runtime and ENTRY pins are embedded. The complete parent is already published in delivery af5cfdc77e95c9cd948e21fc4f4ead8d140970d6, carrier index ed57f040d357aefef4881daa52e7387f4e776d6f and manifest 71257809cfae9c5e982118f06bce8f5409be4aa1. No selected-source reconstruction is required.

The generator and all required original units/emitter are included. PATCH.json contains all four complete before/after bodies, five complete added bodies, eight exact relocated bodies, and both complete before/after units. COMPLETE_SOURCE_RELATION.json also binds the full manifest, PROFILE and ENTRY inverses. After a temporary filesystem reset, this last 2,138,770-byte document was recovered from its complete frozen inputs; its bytes exactly match the original observed SHA256 and Git identity. The recovery did not rerun a source gate or alter an execution record.

RUN_SOURCE_ONCE.v1.py and RUN_GENERATOR_ONCE.v1.py preserve the original local execution paths as historical controls. Those temporary paths no longer exist after the reset; use the portable CLI above for a new identity.

## Client and reference status

The complete prepared client16 is included. Only optim/lr_scheduler.py changes: PolynomialLR and its export are appended. Every old scheduler class/helper and the other 15 files remain unchanged. Source-only client execution 66771 passed (0.480852 CPU seconds / 0.4869475080049597 wall); its exact tool terminal observation is included. Its original disk REPORT and TERMINAL were not retrieved before the temporary filesystem reset. The prepared client body was reconstructed from the frozen whole generator and original module; it is not a new application qualification.

The fixed 24-case/199-stage plan, complete reference worker, unchanged original supervisor, request, and exact derivation are included. New reference execution 53475 failed: child exit -9, observed CPU 5.874072999999999 seconds / wall 5.999749203998363 seconds, both EOF true and cleanup complete. No worker report or completed case population was observed. The signal origin is UNKNOWN. The complete received tool stdout is preserved separately and explicitly is not a fabricated disk TERMINAL.json. No reference or native application PASS is claimed.

The first pure reference-control derivation failed its reverse-substitution assertion because a broad factor-to-power replacement collided with already existing power field names. Version 2 narrows that change to three complete contexts and passed preparation before the reference execution. The original failed control remains included.

The shared Torch copy completed under its own original copy limits and its small controls/reports are frozen. Its 5.8 MB physical manifest and 9.7 MB detailed census had not been Git transported before /tmp reset. They are not claimed as complete current custody, and no future request may reuse the deleted physical identity.

## Limits of this increment

This is complete source and prepared-client work. No PolynomialLR native65, MACHINE64, HIA numerical cohort, or successful fixed-Torch reference has completed. Complex-valued learning rates, Tensor learning rates, and unbounded integer results are outside this finite scalar profile; unsupported behavior is not counted as PyTorch compatibility. The newly introduced power path still requires actual bitwise numerical comparison. Source-only success does not grant native execution, full Owner, whole SOURCE, hard cgroup, or complete PyTorch qualification. All prior D7 files and prior execution identities remain immutable.
