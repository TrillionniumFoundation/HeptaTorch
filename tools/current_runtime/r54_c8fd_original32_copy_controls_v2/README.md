# Original32 control 14: isolated copy construction

The actual v1 run stopped before control 14 could enter the SOURCE binder, with `PreparationError: ambiguous dependent identity`. The [complete failure and all original records](../r54_c8fd_original32_failed_v1/README.md) remain intact.

This correction makes exactly **two executor edits**: add an isolated in-memory copy constructor and use it in control 14. The copied input retains every original byte and the original locator remains readable. Only the SOURCE-contract endpoint points to the injected copy. Copy registration does not enter the general path/pin rewrite maps.

The generic `put`, `replace`, `rebind`, proof builder, reader, NoEffects guard and all original `STAGES` remain byte-identical. Control 26 retains the original rename behavior. The original **9,232-byte plan**, all **32 controls** and refusal predicates are unchanged. The final executor is **33,010 bytes**, SHA-256 `43f7c3b205daf39e786b2b3ba8c879113e3ba218469736d7378a54e123b6229c`.

## Actual preparation

All **27 prepared files** have complete Git byte verification. The create-only v2 materialization exits **0** without timeout, writes all **eight original controls**, verifies their complete readback, checks both Python ASTs and the complete ten-step cumulative executor and caller inverses. Both unbound-entry controls reject with **zero external reads**.

The materializer retains **15 CPU / 30 alarm / 35 outer seconds / 512 MiB**. The subsequent full original32 caller retains **900 CPU / 1,200 alarm / 1,210 outer seconds / 2 GiB**. SOURCE retains **180 seconds / 2 GiB**. New v2 directories preserve all v1 files and failed-run evidence.

This commit installs the corrected controls. Genuine ready-request materialization and a fresh execution of the entire original32 population are tracked next; no original32, original3043 or full-project qualification is granted by installation.
