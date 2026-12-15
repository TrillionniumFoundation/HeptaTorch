# Original transpose failure: immutable full-log transport

The original2026 run49397953010 failed its168,912-field comparison. The original2044 run49404769628 failed the same comparison and skipped its later AD stages. Both original failures remain unchanged.

The read-only diagnostic run49418759034, attempt1, job152113279043, head29384453c91365a9bc24896e9ce2f0caa3e99c28, completed successfully. Three ordinary dedicated full-job-log reads returned Transport closed; this tool transport error does not change the actual diagnostic result.

The new [workflow](../../.github/workflows/transpose2026-original-log-blobs.yml) reads only that completed diagnostic run, attempt jobs and full log, validates all original start/manifest/part/complete records and provenance, and preserves the exact log plus every recovered original UTF8 role in at-most1MiB immutable Git blobs. Every part's full identity is computed before POST and independently GET-read afterward. Uncertain POSTs are reconciled only by GET of that exact identity. The requested actions:read and contents:write permissions do not predeclare actual token policy or success. There are no ref writes, workflow dispatches, tensor executions, or repeat downloads of the1.22GB original product artifact.

- complete-review.json contains every execution source, full forward/inverse derivations, original controller and all16 unchanged helpers.
- master.json gives every source and receiver identity.
- root-review.json and peer-review.json give independent complete-source review.
- static-check.json is ROOT's actual whole-source V8 recomputation; it is not Python/native execution.
- receiver.js restores complete UTF8 bodies from actual Git parts and invokes original-receiver.js unchanged.
- original-terminal-sdk.json preserves original successful diagnostic API and failed log-read response.
- original-third-read-error.json preserves the third original Transport closed response.

New execution, complete original log recovery and the actual comparison-difference files are still pending in this source publication. No numerical qualification is granted. Default800/15 and full-contract counts0/2590,0/688,0/17 remain unchanged.
