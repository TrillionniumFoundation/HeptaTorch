# Whole report readback for the completed typed3104 failure recovery

The read-only recovery run50020320350/job154191831734 completed successfully and uploaded artifact17101604467. The original native run49995519702 remains failed. Two attempts to retrieve the entire recovery job log through the current connector returned Transport closed; the cause was not inferred.

This reader downloads the exact 4,167,057,919-byte recovery ZIP and verifies its full SHA-256. It validates all three ZIP members, the complete manifest and both checksum lines, every TAR member header, mode, ownership, timestamp, file payload digest, link target, archive padding and EOF, using the original audited helper. The helper changes only its two accepted archive-root sets from runner-temp/workspace to diagnostic/workspace. The complete source inverse and unchanged AST nodes are checked before using it.

Three original JSON reports are retained whole. The full recovery-result.json contains both complete first-session and actual3104-reference reports; this equality is required before exporting every original result byte through the unchanged base64-zlib transport. No report field is removed. The complete original diagnostic JSONL, raw frames, decoded Owners and original CAS remain in the authenticated recovery artifact.

No archived source, compiler, native runtime or Torch is executed. This verifies recovery-report custody and cannot change the original numerical failure, infer an absent failed poststate, qualify typed3104, or promote the public runtime.
