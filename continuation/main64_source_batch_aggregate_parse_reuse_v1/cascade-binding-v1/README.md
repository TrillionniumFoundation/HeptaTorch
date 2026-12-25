# Aggregate parse-reuse: explicit M / Q / outer binding

This component binds the fixed aggregate parse-reuse Batch and helper to the current 4397 observing materializer, two-cold controller and outer workflow/preflight. It creates no YAML, dispatch, branch update, fixture or HIA source change.

## Complete changes

The materializer changes exactly one complete BATCH constant; its 13 complete top-level definitions, including two nested definitions, remain byte identical. Q changes five fixed constants, and workflow/preflight each change three. Across the four runtime programs, all 53 complete top-level definitions and all 61 definitions including nested functions are retained byte for byte.

The three complete JSON inputs are derived from their complete predecessors and the actual fixed dependency unions. Four M fields, seven Q fields and four outer fields change; every other complete field remains identical. Derivations include the whole forward and inverse literals/fields, exact runtime additions/retirements/replacements, and original descriptors. The previous mutable-path M and MI are also preserved as complete before aliases.

The runtime descriptor counts are:
- M: 874 files, 129 Python files, 103207386 bytes.
- Q: 877 files, 131 Python files, 103610593 bytes.
- Outer: 900 files, 148 Python files, 104546459 bytes.

These are complete descriptor unions. The small review does not reread their entire runtime bodies. Both pre-existing empty files are retained.

## Original contract

The new Batch still binds five slots and runs/reads with three arguments; all nine source stages and the final index8 are unchanged. M keeps eight bind slots and ten run/read arguments, complete original Conv and final SOURCE reads, physical source82 checks, the original-object domain and cold-before-admission behavior. SOURCE5012/47bbc, all 4397 HIA functions, clients, objects and original68 retained dependencies are unchanged.

The complete original sixteen-phase budget remains 10,500 seconds in phase caps, 11,524 for run, 600 for independent read and 12,424 for the controller. Batch run/read each retain their original 600-second cap; each builder retains330 and each tool120. The shell limit remains12,514 plus original30-second kill allowance; execution step211 minutes, step sum247 and job249. All fourteen source limits are unchanged.

The outer role lists remain exactly536 total /209 priority /25 required whole files, in their original order. The shared console limit remains2MiB and the complete workflow input remains below1MiB. M's original put/read and Q/outer's report gates are preserved by whole function equality; no capacity fit is inferred.

## Finite author review

The new finite review completed 3044 checks over 29 complete small files / 5531365 bytes. It reconstructed all seven outputs, checked each complete source/input inverse and descriptor union, and compared the original function bodies, budgets, roles, source mappings, empty-file records and retained domain. The initial review metadata incorrectly used M's15 definitions including nested functions as its top-level count; that assertion was corrected to13. No execution/source pin changed. The old review-input metadata is preserved under before/.

Entry: Function(entryRaw)()(IO,H), using replay_review.js. The complete result must equal the sealed binding-findings.json bytes. No old CLOSED entry or complete SOURCE review is invoked. The final successful author review was performed once; the replay loader was checked without repeating it.

## Publication and qualification

The Batch/helper component is separately fixed by READY-source.json b3bb4872b9811790cc058e5a9561431f354a8b52. Its own finite peer is distinct from this cascade review. The cascade's independent peer is attached separately when sealed.

Root must publish the new Batch plus these M/Q/outer identities and the final YAML atomically; the two M paths are reused, and publishing them alone could leave an old input/consumer on the current branch. Root remains the only ref/workflow activation writer.

No actual CPython, source reconstruction, compiler, linker, HIA image or numerical test runs in this package. Whether aggregate parse reuse meets600 seconds and the actual heap/report/console bounds remains pending. BN dead-parameters, NLL, Gather and all other optional source components are not integrated.
