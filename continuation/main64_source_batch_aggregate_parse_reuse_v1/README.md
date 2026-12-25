# Exact aggregate parse reuse for the existing nine SOURCE stages

This is a SOURCE-only successor to the fixed unit parse cache. It changes the helper, the Batch program and their complete input descriptors. It does not change any HIA function, aggregate source, manifest, client, original parser, original check_sources, parent reader, stage workload or toolchain limit.

## Behavior

The unit cache retains its own 32 MiB raw-key / 128-entry limits. A separate aggregate cache admits at most 256 MiB of raw keys and 16 entries. These are transient Python cache admission bounds, not total heap bounds and not changes to any of the fourteen toolchain limits.

Cache admission requires exact bytes and an exact bool mode. Each key is the complete (mode, raw) pair. A miss forwards the actual mode to the original parser. Ineligible, oversized or inactive requests still use the original parser. Only successful original parses with the complete frozen eight-field result are inserted. Hits return fresh dicts, lists and callee sets; immutable bytes, strings and tuple values may be shared.

The original exact-builder loader interception and all code/signature/regex/limit guards remain unchanged. Each public batch run or independent read has a separate context. The original loader is restored in finally, and both pools are disabled and cleared. No physical read, identity/stat fact, parent report, SOURCE calculation, caller graph, ABI check, effect check or semantic qualification is cached.

All nine SOURCE stages and the original 600-second deadline remain. SAVED output still requires the original independent STOPPED read. The report's existing unit_parse_reuse field now explicitly discloses the separate aggregate pool and the exact helper identity. It contains no hit counts that would make run/read reports differ.

## Fixed working set and limits

The separately authored whole-metadata census identifies 14 aggregate identities, totaling 215,190,972 raw bytes, eligible through the unchanged exact 75f builder loader. It identifies 85 eligible unit keys totaling 24,375,849 bytes. The complete chain has 15 aggregate identities totaling 229,890,130 bytes; current86 uses a different loader and remains outside this cache.

The two pools can admit the identified eligible raw-key sets. This is not a measurement of actual hits, execution time, process RSS, native image size or completion within 600 seconds. Frozen parse values, fresh returns and all other SOURCE working objects consume additional memory.

## Complete derivation and review

The helper has five complete literal changes. Batch has five, with 18 of its 20 top-level function bodies unchanged; only the policy and its bound check differ. Six complete helper functions, including freeze, thaw and the original context manager, remain identical.

The new runtime declares 849 files, 115 Python files and 101,768,807 bytes. Only the old helper and Batch runtime paths exit and the corresponding new paths enter. The other 847 descriptor identities, including both genuine empty fixtures, remain exact. The input changes only program, files and full_file_bytes.

The author performed one new small static review: 3628 checks, 12 whole paths and 1,709,202 bytes. It verifies the full forward/inverse sources and JSON fields, actual interface preservation and complete runtime descriptors. It does not claim to reread all 849 runtime bodies. The independent held peer is separately recorded and found no blocker in its specified delta scope.

## Replay

Load replay_review.js as a parenthesized function expression and call it with the existing complete Git-blob IO and identity helpers:

    await Function("return (" + entryRaw + "\n)")()(IO, H)

This runs the new small source review and requires exact equality with findings.json. It does not invoke Python, the original SOURCE workload, native tools or any previously CLOSED entry.

## Publication and downstream work

READY-source.json contains every publication pin and every required existing current path. It includes original whole-file aliases, the independent working-set inventory and the finite peer report. Root remains the sole ref writer. M/Q/outer descriptors must explicitly adopt the new Batch/input/helper; their original SOURCE4397, object domain, 68 retained files, sixteen phases, role budgets and all existing limits remain obligations of that separate binding.

No Actions activation, log/artifact request, numerical qualification or timing claim is part of this package.
