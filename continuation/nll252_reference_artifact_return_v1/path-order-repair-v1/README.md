# Fixed POSIX member-order repair

This is an unbound SOURCE candidate. No production consumer, HOSTED factory, Python test, archive, log, original entry, CI or ref was executed or changed in this task.

## Exact defect and correction

The unchanged reference retainer `6624c6e35724663dccdbba900ace2d03a14c349e` collects ordinary files as `Path` objects and returns `sorted(result)` from `physical_files()`. Runtime files share one canonical POSIX root, and installed snapshot files share a separate canonical POSIX root. Sorting either group therefore compares relative path components in sequence.

The old Python consumer `69b0b8aae3e88ef986c0e713399a37a630a326f1` and HOSTED reader `2729744c7359988907309eee3ae7d330665421db` instead sorted whole path strings in their INDEX order assertions. For example, the retainer places `a/file` before `a.log`; whole-string order reverses those entries. The original order assertions are retained.

The new Python source changes the runtime and snapshot sorting keys to `PurePosixPath(name).parts`. Its only other change is the isolated PROGRAM_PATH constant. All 30 other top-level functions are unchanged.

The new JavaScript source adds one pure component comparator and supplies it to the existing runtime and snapshot sorts. Each component is compared by Unicode codepoint using `codePointAt` and explicit one/two UTF-16 code-unit advances. Shorter equal-prefix components and tuples sort first. It performs no locale comparison, normalization or case folding. In particular, U+E000 sorts before U+10000 even though default JavaScript string sorting reverses them. All 38 other private functions are unchanged. Its SOURCES constant changes only the consumer and consumer-template authorities.

The fixed input/source21 order and the fixed installation report/wheel tuple order are unchanged. Canonical paths, duplicates, regular-file ancestors, modes, complete identities, CRC/EOF, missing records, selected raw bytes versus descriptors, original statuses and qualification boundaries remain guarded by the original code. All policy and limits values are identical in both predecessors and successors.

## Complete source derivation

`complete-source-derivation.json` contains the full five original sources, full four successor sources, three Python literal operations, three JavaScript literal operations, one consumer-template field operation and two HOSTED-template field operations. Forward and inverse checks are exact. The retainer itself is unchanged.

The original failure identity supplied by root is recorded only as motivation. This task did not fetch that failure payload, actual INDEX, original archive, or fixed wheel member manifest. It does not claim that the repaired programs have consumed the failed artifact.

## Finite regression source

`finite-tests/runtime-roster.json` fixes 11 files and 422508 bytes, including the 11692-byte finite input. The scripts each verify 10 source files totalling 410816 bytes; the finite input has its own explicit SHA256 and complete reported identity.

There are eight Python methods and eight JavaScript methods. They cover explicit component vectors, dot/hyphen/prefix names, decomposed and composed Unicode, supplementary Unicode, original retainer ordering in a tiny POSIX directory, both repaired INDEX order gates, rejection of old whole-string order, fixed source order, duplicate members, wrong source identities, canonical path and ancestor rejection, complete source inverses, unchanged policy/limits, UNBOUND inputs, and truthful incomplete status.

The Python test extracts only the original/repaired pure INDEX function and six helpers, plus the original retainer's need/regular/physical_files helpers. It creates 15 temporary ordinary files with at most 70 payload bytes, including a real empty file. The JavaScript test extracts only the exact pure INDEX dependencies and comparator; it never constructs the HOSTED factory or calls readAndSave. Synthetic 252 case-ID names satisfy the existing required-name shape without executing, creating or qualifying any worker results. Four tiny snapshot metadata rows are a deliberately private fixture domain; production authority loading and its fixed 12567-member gate are never invoked or bypassed.

Both test scripts are unexecuted. The JavaScript test source received syntax-only compilation; the returned function was not called. A future finite run requires root approval and peer review, complete input identities before invocation, CPython 3.12 on POSIX, Node.js standard builtins without preload, complete stdout/stderr, and nonzero failure propagation. The roster proposes 120 seconds plus 10 seconds cleanup per command inside a separate 6-minute finite job. No workflow or actual target is created here.

## Binding and admission boundaries

Both production templates remain UNBOUND with null actual targets, capture and artifact metadata. The Python producer still enforces its original 1200-second task, 2 MiB total packet budget, 400000-byte physical parts and 5 GiB disk bound. The reference workflow remains unchanged at 45 minutes, worker 300 seconds, retention 210 seconds and upload 60 seconds.

Neither original artifact 17894316738 nor any CLOSED GET/entry may be replayed. Root handles any new preserved carrier and its independent metadata admission. This sorting repair does not admit artifact 17899433539, invent a target, create a relay protocol, or assume that a failed-retention artifact has the original outer layout. Future workflow, bound consumer input and HOSTED actual entry are separate, explicitly reviewed work.

Original SOURCE, native, PyTorch and numerical qualification remain absent. A finite test pass, if later obtained, would concern only this local SOURCE correction.

## Publication

Only the new path-order-repair-v1 namespace is authored. Original files and refs are unchanged. HANDOFF lists the complete new payload and existing source authorities. The full original large wheel/source manifests are referenced by their unchanged identities; they are not duplicated into a new authority object or claimed freshly read here.
