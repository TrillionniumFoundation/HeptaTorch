# Current c8fd original 276-process SGD qualification

The unchanged original qualification completed in job `1a2c46af2e4-49c7-1b89e`. The baseline retains **8/112** passes and its original failures; the current image passes **112/112**, and the lifecycle regressions pass **52/52**. The six ordered groups contain **276 native process records** and **12,892 frame pairs**. All **489 qualified inputs** remain unchanged.

The current native image is 16,773,120 bytes with SHA-256 `a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef`. This execution uses the previously built `r54-module80-cold-v4/native/heptatorch` image. Its identity agrees with the later supervised original-65 build. This qualification itself performs no new cold build or fresh machine graph audit.

## Original execution and resources

The qualifier exited with code 0 after 8.590221119986381 seconds. The original supervisor/group/session/cleanup budgets remain **900/600/120/10 seconds**. All native records retain complete stdout/stderr EOF, original command provenance and native image identity. The original baseline failures remain in the complete report and captures.

The original launch response was lost during a shared in-memory session reset. This package labels the recovered status and streams explicitly. Supplying the identical frozen launch and idempotency key returned the same job with `reused: true`; it did not rerun the qualification. The recovered response is retained as original MCP text and is not represented as the initial launch response.

## Complete original captures

The separate archive job `1a2c47a324f-49c7-1ba60` read all **2,005 original files**, totaling **10,375,513 bytes**, from the completed qualification output. It reopened every tar member, compared whole member bytes, and then checked original contents, metadata and directory membership again. Its 15-second CPU, 30-second alarm, 35-second outer and 256 MiB limits apply only to the archive operation.

The archive is `COMPLETE_ORIGINAL276_OUTPUTS.tar.gz`, **1,031,265 bytes**, SHA-256 `0e9fcdf110d6f3564e523508d92e8442452e5ceabe1d1203e344645f62830af8`. Complete bytes are stored in the adjacent base64 JSON envelope. Decode its `data_base64` field and verify its whole byte count and SHA-256 before extraction. The member catalog records every original member.

The qualification report, catalog and archive were transported in **38 complete pages**. All original MCP response strings and final immutable file observations are retained under `transport/`; whole byte counts, full SHA-256 and unchanged version tokens were checked.

## Review and scope

`review/REPORT_STAGE_REVIEW.json` preserves the earlier report-only review and its then-pending archive flag. `review/FULL_TRANSPORT_REVIEW.json` and `review/CURRENT_DELIVERY_STATUS.json` record the subsequently completed archive transport. The root independently replayed all 276 process records, six group totals, 12,892 frame totals, native identities, resources and 489 input stability observations. Separate independent semantic replay of every raw per-case capture has not been claimed.

The finite original SGD comparison has passed. Full optimizer qualification, original 3043 numerical qualification, and the full PyTorch rewrite remain open. The overall project remains **HOLD**, with its broader contract blockers unchanged.
