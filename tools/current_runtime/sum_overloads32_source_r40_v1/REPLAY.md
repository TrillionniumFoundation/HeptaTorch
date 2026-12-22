# Actual portable replay and rejection evidence

The source-only portable reader ran twelve separate supervised Python invocations. It reconstructed all 45 source files, reversed all 45 to their exact parent bytes, reconstructed all 13 frontend files, and reversed all 13. Each entry point also actually rejected a corrupted indexed payload, its wrong exact parent, an existing output directory, and optimized Python. All eight guards completed with nonzero child exit status, no new output or preserved existing output, and complete owned-process cleanup.

`evidence/portable-report.json` records the result. Full child requests, terminal receipts and stdout/stderr contents are preserved in `evidence/portable-phase-records.json.gz.b64`; the decoded pin is in `EXTRA_DECODED_FILES.json`. The reader code, complete request, prior reader code, and exact reader adaptations are included. All accepted files were reread in full with their nine physical fields at the final gate.

The earlier 133-file package is preserved byte for byte. `EXTRA_DECODED_FILES.json` describes only additional carriers; the original `DECODED_FILES.json` remains unchanged. These source-only checks did not run a compiler, the native tensor runtime, or Torch, and they do not transfer numerical qualification. The separately recorded 32/32 and original 12/12 actual native results and both cold builds remain the numerical and build evidence. The independently assigned 2130+14 integration gate is not promoted by this package.

The SDK carrier stores the actual captured MCP request/response objects, including the first process-start transport error and exact-idempotency reconciliation. No missing response was reconstructed. Git refs are not changed by these entry points.
