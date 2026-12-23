# F64 CopyBackward Saved diagnostics

This standalone source component reproduces the qualified native image `17f8fea04a11277ef2bf7fc525c68a95c9dd78ab9bf5e662f8ed3c0a1f6a0558` and runs all 204 controls. The published c97e parent and its original eight error-text failures remain unchanged.

The HIA change adds the read-only `61139` query for an actual stale F64 Copy Saved edge. The Python client uses the returned shape and expected/current versions to produce the complete observed PyTorch error message after a failed backward. The query does not cache failure context or modify the failed-backward transaction. A second whole-function change admits the already implemented root Clone kind 17 through the complete F64 DAG validator, including its original ownership, topology and Saved checks.

## Reproduce the actual public run

Run with Python 3 and the pinned HIA compiler and linker:

```sh
python3 -I -S -B run.py \
  --output /absolute/new-output \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session \
  --inputs-sha256 15e666508b371d0131d788d0f3574eeaf20eb36a5e438eb330ce200d220ac8c0
```

The output directory must not exist. The package restores its complete c97e basis of 60 source files and 208 qualification files. It verifies the exact forward and inverse transformations of all 60 source files, invokes the original builder for 42 actual compilations and one link, verifies all 42 object identities and the image, and runs the controls. No historical host directory is needed. An optional `--basis` accepts only the exact complete parent60.

The compiler is 729088 bytes, SHA256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. The linker is 450560 bytes, SHA256 `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. These remain explicit pinned tools; this scope does not claim to regenerate the compiler or linker.

## Actual qualification

| Population | Cases | Result |
| --- | ---: | --- |
| Original copy contract | 52 | 52 passed |
| Original F32 CopyBackward | 22 | 22 passed |
| F64 derivation of the original CopyBackward cases | 22 | 22 passed |
| F64 extended copy cases | 14 | 14 passed |
| Old-graph, shared-history and Saved cases | 26 | 26 passed |
| New Saved/Clone cases | 16 | 16 passed |
| New successful Clone/backward cases | 16 | 16 passed |
| 61139 protocol controls | 36 | 36 passed |
| Total | 204 | 204 passed |

The 168 differential cases include full numerical, metadata, ownership, lifetime and fresh-process wire replay comparisons. Actual Torch references are included with their producers and request identities. The public replay consumes these frozen actual references; it does not run Torch anew. The new Saved and positive references were produced by Torch 2.15.0+cpu.

The 36 protocol controls retain 22 rejected-query/failed-backward checks with exact complete owner bytes and backing pointers unchanged. The 14 successful query controls require identical complete bytes, all 84 words and all eight tables. They record the actual backing pointer: a successful existing transaction may commit an identical owner at a new address. The original stricter 36-control run and its complete observer inverse remain archived.

The native image has 3991 functions in 42 units and 32751 actual external calls, leaving 17 calls below the unchanged 32768 limit. All 14 compiler limits remain fixed. The native delta contains two complete function replacements and three new helpers, with no additional owner moves. The qualification frontend is the explicitly pinned 13-module client; only its complete `_tensor.py` changes. This independent package does not replace or confer qualification on the cumulative 14-module frontend.

## Query contract

The request is `(61139, public_target_handle, 1, 0, 0, 0, 0, 0)`. Schema 1 and zero reserved words are required. An invalid or dead public handle returns status 1; invalid schema or reserved words return status 7. Healthy, unsupported, or unmatched graphs return value 0 and an empty payload. A matching stale F64 Copy Saved edge returns value 1 and eight little-endian unsigned words: rank, four shape words, expected version, current version, and tag 3.

The bounded traversal follows the original Saved-preflight ordering. It verifies actual Saved/Version bindings, geometry and private history before reporting a match. It does not infer the error from a previous failure or skip an earlier unsupported value-dependent node.

## Restore the complete recorded execution

```sh
python3 -I -S -B restore_recorded.py \
  --output /absolute/new-recorded-output \
  --report /absolute/new-recorded-report.json \
  --inputs-sha256 c31397a726270fcb6b73984a418244f5bc8008f6c0d0e11f291b1ca715185682
```

This independent restore was actually executed and compared all 4714 members, 65250556 restored bytes and their modes. The archive retains 169 complete native/replay request and response pairs and 1019 complete raw owner observations stored in 702 distinct compressed files. Every observation was decompressed and checked for EOF, size and SHA256; the decoded observations total 445180720 bytes. Repeated identical observations legitimately reference the same compressed file. Source files and cold products omitted from this record archive are reconstructed by the separately pinned source archives and original cold build.

The original c97e eight text failures, the first Saved finder failure, the Clone-route eight failures, the strict successful-query pointer failures, and the first archive counter assertion remain preserved. None are relabeled as earlier passes.

`QUALIFICATION.json` binds the public authority and complete reports. `INDEPENDENT_HANDOFF.json` records the earlier native qualification stage, before the later public replay completed. This scope proves the stated Copy/Saved and Clone populations. It does not claim the full PyTorch API, all Copy domains, the entire rewrite, or a cumulative runtime qualification.
