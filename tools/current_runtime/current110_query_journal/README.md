# Isolated transactional Owner query journal

This endpoint adds a bounded journal for the original inspection request, query mode 7, actions 2 and 3. It continues through the complete original entry, query, finish and requires-gradient synchronization. Successful requests retain the actual Owner. Error replies restore the original Owner words, all 64 reply bytes and all 5,056 scratch bytes before entering the original whole-Owner transaction.

The exact candidate Owner source is 52,179 bytes / `91f22118959724176c6fef534b6b2e933e272df09c55d362bd33a4618af1f58c`. Its direct canonical 20,509-byte source inverse is retained. Of the ten original Owner callable bodies, only `step_impl` changes; two private helpers are added. All nine other original callables and the aggregate runtime remain exact.

## Admission and recovery

The fast branch checks the complete 96-byte request, reply and scratch capacities, the original live descriptor bound, and every relevant descriptor page before changing descriptor words. Missing, incomplete or out-of-range pages return to the original transaction. Allocation failure also follows the original transaction. The maximum journal is 529,472 bytes for 65,535 descriptor words across 256 pages.

Root independently executed the original source-control reader. All seven header-admitted boundary cases, the full maximum descriptor population, 48 original-entry cases with explicit query-root cuts, four adversarial whole-entry cuts, 96 truncated request prefixes and both removed-restoration mutants pass. The entire 3,354,295-byte proof is byte-identical to the original. The actual root process took 42.356 seconds.

Root also executed the complete original write-set reader: both fixed-point control-flow computations, all direct stores, all collector callsites and all 426 complete body bindings. The entire 4,537,114-byte proof is byte-identical to the original. This process took 6.736 seconds. These are source and explicitly cut model checks; full native qualification belongs to the separate workflow.

## Recorded native diagnostics

The recovered two-process diagnostic recompiles the changed Owner object and relinks against the other 63 exact objects. Its 16,777,216-byte image exactly reaches the original 16 MiB image limit. It does not supply a complete 65-process cold build.

The actual bounded candidate diagnostic passed 11,812 original frames, three 128-request repeat controls and 24 native boundary cases, with 12,220 completed frame pairs, clean EOF and native exit code zero. It took 50.369 seconds within the original 60 CPU / 90 wall-second diagnostic limits. The original image's separate run under those same limits timed out; that failed report is retained. The saved-handle failure path absent from this finite native baseline remains covered separately by the complete source/cut proof.

The diagnostic reports under `diagnostics/` do not qualify either full original 3,043-case population. Root replayed the complete source proofs; reviewing these native reports has a separate scope from replaying a complete raw native artifact.

## Formal isolated execution

The workflow restores `runtime/current110_query_journal` from the complete canonical source archive and all 58 existing transplant steps, followed by three exact whole-file changes. The other 107 source files, all 28 client files, the aggregate runtime and all 14 original limits remain exact. The complete 14 control/source inverse chains retain 52 forward edits and their exact reverse restoration.

The original 65-process cold build, 64-object machine/stack analysis and both original 3,043-case bridges run against this explicit isolated endpoint. Each population retains 24 batches, 48 processes, a 1,200-second worker limit, a 1,300-second outer limit and 4 GiB memory. The completed formal attempt passed all preceding source/build/machine/bridge stages and failed both original3043 stages; complete artifact analysis is continuing.

The workflow supports manual dispatch and a narrowly scoped main-branch push trigger for its own workflow file. The complete trigger-only inverse and fixed checker-pin update are retained under `formal-evidence/push-trigger/`. All original commands, permissions, populations and budgets are preserved. The new complete source preflight actually passed again after restoring all 110 original members from the fixed R54 archive.

The original local adapter run passed its first four tests and was killed by SIGKILL during the fifth full-population fixture after 25.553 seconds. Its signal cause was unobserved. The report and both streams are retained in `formal-evidence/actual-local/`; the entire original test remains required in CI.

The [subsequent independent local recovery](bridge-recovery-v1/README.md) has now passed both full-population fixtures and the entire unchanged 12-test / 91-check suite twice. Complete real helper and descendant cleanup records are preserved, and root verified the complete test-source inverse and every process stream. The formal run 52906211096 has completed. Its first ten steps, including complete source110/build65/machine64 and original bridge tests, passed. Both original3043 steps failed; full original artifact analysis is continuing. The separate [HIA bulk-IO candidate](../current110_owner_journal_bulk_io_v1/README.md) preserves all52 original entry/cut model results, actually compiles/links to16,773,120 bytes, and is undergoing a separately recorded complete copy112 diagnostic after exact byte recovery.

## Evidence

- `formal-evidence/DELIVERY_LEDGER.json`: original isolated package and original execution states.
- `formal-evidence/preparation/`: complete preparation sources and inverses.
- `source-controls/`: original control checkpoint, complete proof envelopes, recovered diagnostic build and original write-set reader.
- `root-review/`: independently executed readers, process records and complete-proof comparisons.
- `COMPLETE_OVERLAY_INVERSES.json.gz`: executable complete inverse package; its exact base64 transport is retained under `formal-evidence/`.

Canonical production and global default selection remain unchanged. This implementation closes no complete PyTorch subsystem contract. Complete SOURCE/original32 recovery, both full original3043 runs and all seventeen full contracts remain open.
