# Operator Union two-cold client14 contract repair

This package fixes a deterministic admission mismatch before the first HIA compiler process. It also preserves the original cold exception in a small bound summary and gives complete diagnostic files explicit priority inside the existing shared 2 MiB console budget.

## Actual failure and exact cause

Run 51646746731, job 159642458724 completed its original fresh SOURCE run and independent read. Its cold child then exited 1 after 2.7844800920000807 seconds. The complete 494-byte child stdout reports `actual_HIA_compilation: false`. The 500,722-byte inner cold report was INDEX_ONLY; its traceback has not been obtained. This package does not reconstruct or claim to have read that missing report.

The complete captured core report contains the fourteen physical identities for `repair/metadata-stage/client14`. Every identity matches the frozen joint input 5cfc6f2946308c27d4ce9b8bf1675a0bc2c501d5 `expected_client14`. The original metadata producer 76045 explicitly builds and returns this derived eight-operation client as `after_client14`.

The old cold consumer instead compared this derived set against the earlier recovered `CONTRACT.after_client14`. Three modules differ:

| Module | Recovered original bytes | Derived build-client bytes | Derived Git blob |
| --- | ---: | ---: | --- |
| heptatorch/__init__.py | 2,408 | 2,713 | e28201ea72ef226c7c9c38fe3d864e850e060c32 |
| heptatorch/_functional_binary.py | 7,133 | 9,165 | 2de0e92ebdad8671a9a6223b78dcfad4102f6108 |
| heptatorch/_tensor.py | 103,233 | 106,952 | 81c744bf4ad43422c268e2aa157a69bae0c9a28b |

The earlier comparison must reject these fixed, correctly derived files. This is a source-proven blocker; the original missing inner traceback remains unavailable.

## Repair

`source_state` now independently reads every byte of both roots. The recovered `hardsigmoid-client14` still has to match the complete original contract. The metadata-stage build client has to match the full fixed joint-input `expected_client14`. Both paths and full maps must also match the complete metadata report. The final public `repair/client14` remains separate.

The new pure contract checker is called by the actual SOURCE admission. Its fourteen observations include one complete positive pair, the historical wrong-domain comparison, and twelve rejection mutations covering swapped roots, missing or extra modules, wrong hashes, a Boolean byte count, and an extra identity field. The original exact dictionaries are checked again after the mutation controls.

The controller preserves the original outer failure and additionally binds the entire cold report to the exact stopped child's receipt and complete stdout. Only then does it copy the original `error` and/or `retention_error` fields, including complete traceback strings, into `cold-qualification-summary.json` and the workflow summary. No exception text is shortened or substituted.

## Console retention

The original emitter's allocation order was based on file size. Moving a role earlier changed its output position but did not reserve payload space. The successor retains the complete original read, identity, framing, index reservation, and output loop; it changes the allocation ordering to prefer:

1. `cold-qualification-summary`
2. `cold-report`
3. `cold-process-json`
4. `cold-process-stdout`

All fifty original output roles remain in their exact original order. There is still one 2 MiB output budget. Every available file is read completely; every role keeps its complete index when a full payload cannot fit. The artifact still contains all original files.

Six additional emitter SOURCE controls recreate the size-order failure, verify the priority payload is complete, decode all emitted parts, check every index and role position, and reject duplicate or unknown priorities. These controls run locally inside the existing emitter; they do not create an additional console budget.

## Unchanged execution contract

The final workflow contains 267 runtime paths, including 139 Python files and 15,388,200 complete bytes. The cold input contains 263 paths, 136 Python files, and 15,245,117 bytes. All original 261 SOURCE dependencies and 243 core dependencies remain exact.

The independent preflight program is byte-for-byte unchanged. It compiles the complete pinned Python population before importing project code and calculates the actual total bytes from the new input. There is no stale hard-coded byte total. The YAML changes only its three externally bound workflow-input SHA256 values; its 269 current and 68 retained checkout paths are unchanged.

Recovery remains 2,040 seconds; producer and independent SOURCE reader each remain 600 seconds; the cold phase remains 2,040 seconds; each builder remains 330 seconds and each compiler/linker 120 seconds. Complete reports retain 64 MiB, process receipts 4 MiB, generic custody 32 MiB, and the cold output tree 1 GiB. The execution step remains 100 minutes and the job 110 minutes.

The same final source, all fourteen builder limits, 52 units, two sets of 53 compiler/linker processes, two sets of 56 products, 48 original object identities, and 22,179 source-call/physical-relocation requirements remain. No HIA function or client module is edited.

The separate 53-unit backward-inputs cold consumer was independently read. It already selects the recovered original client root for its original contract comparison and has no corresponding derived-versus-original assertion. That workflow is not modified by this package.

## Review and qualification

The complete derivation records thirteen literal-edit groups, thirteen exact JSON field operations, eighteen unchanged full functions, and the full original-to-priority emitter function transformation. `review_entry.js` exposes `runUnionColdClient14RepairEntry(IO,H)`; it reruns the full review and requires exact equality with `complete-review.json`.

The sealed hosted review has 1,212 checks over 259 distinct complete immutable objects totaling 16,135,021 bytes. It validates all runtime path identities, all complete edits in both directions, actual fourteen-module facts, closure totals, unchanged preflight, and exact workflow checkout lists. Hosted review is not CPython or HIA execution.

The new fourteen plus six runtime SOURCE observations and two cold builds still require a new actual job. This package grants no Torch, numeric, or full PyTorch qualification. Root is the sole publisher and actual-run collector; no closed job, log, archive, artifact, or storage endpoint was requested.
