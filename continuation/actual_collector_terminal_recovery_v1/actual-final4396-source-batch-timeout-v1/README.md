# Actual final4396 SOURCE-batch timeout

Fixed observed job: run 51792683849, job 160117497156, head a568b0177024bcdc4e8347d92558da99a3df55b5. This package reads the already captured immutable terminal only. It makes no Actions log/artifact request and writes no Git ref.

## Definite failure

The first twelve prerequisite child processes returned exit 0 with complete EOFs, empty stderr and no forced cleanup. The thirteenth child, source-batch --mode run, reached its original 600-second limit: elapsed 600.056888638 seconds, timed_out=true, exit_code=-9, forced_cleanup=true, terminated group 3014. Both streams were complete and empty; no tracked descendants remained and cleanup_errors was empty. The unchanged P65b strict stop gate rejected this result before its exit-code check.

The next source-batch independent read did not run. Q calls M.run_source and M.read_source only just before cold-a, after both batch phases. Consequently M/O admission, cold-a, cold-b, compiler, linker, image-size checks and numerical execution were not reached in this job. This is not another observed linker exit 2.

## Exact visibility

The complete terminal was reconstructed from six whole pinned parts and checked against all three identities. The fixed console and gzip decoders restored 77 complete UTF-8 files (11,813,689 original bytes); no binary file was emitted. There are 17 INDEX_ONLY records and 440 MISSING records, exactly all 534 original roles. The emitted protocol consumes 1,998,226 bytes, within 2,097,152. All whole report JSON uses the fixed strict integer codec; original raw bytes are preserved, and unsafe decimal integer tokens are never rounded into reported facts.

Within the eight-stage batch, remaining/REPORT.json is whole and reports SOURCE-only PASS. The parameters, pool, dropout, gather and pure-shrink reports exist only as index metadata. BatchNorm and closed-round reports are missing, as are the batch REPORT and FAILURE files. pure-shrink is the latest indexed report, but its complete body and independent-read success are not available. The exact internal function or stage active when the process died is unknown; no timeout stack or progress body was emitted.

## Scope and replay

Function(replayRaw)()(IO,H) reads the listed immutable inputs, verifies the full terminal and all available complete bodies, reproduces findings.json and complete-file-inventory.json byte for byte, and returns the finding. One new complete author reader run passed 4,513 observations over 19 fixed input files. No closed source/ancestor entry was replayed; no Python, HIA or numerical test was executed by this reader.

The author previously authored M, emission changes, and the later Q/outer successor. This is an observed-evidence review, not an independent certification of those authored components. It neither transfers the old observer's binary sizes nor grants qualification to the separately published 4397 SOURCE. Limits and programs are unchanged.
