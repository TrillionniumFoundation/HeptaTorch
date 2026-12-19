# Exact original dtype loader signature repair

This is a source repair for the original first/objects failure from run 50498801739 at c4f1a0488f6a2093b6b2c2ac7ac4f39620f1d280. The complete 1,475-byte stderr is preserved unchanged (SHA-256 4508c911d48be450826ec9b789f25c814354d2ed64950458a79947a9c1480ec2). Its independent single-file transport receipt is also retained. That receipt does not claim that the original application or all 75 diagnostic files were qualified.

## Cause and exact repair

The original arguments observer defines load(path,name,raw). The original objects observer defines module(path,raw,name). Both original observers read complete source bytes with Path.read_bytes(). The previous receiving_module(path,module_name,raw) forwarded all three arguments in their original order, so the original objects module compiled the correct bridge. The later receiving check nevertheless treated the third objects argument, the text module name hia_dtype_object_bridge, as source bytes. hashlib.sha256 therefore raised the actual TypeError.

The repaired route chooses the source and module-name positions using the already fixed original hook. It forwards path, second, third unchanged to the original loader. For the exact original bridge path it requires bytes source, a text module name, complete equality with Path.read_bytes(), and the complete source-owned catalogue identity before compilation. It re-reads the complete original bridge after the original compiler returns. It does not encode text or normalize line endings. Every non-bridge module still uses its original loader and remains unwrapped.

The arguments and objects observers, ReceivingBridge.load, all original object and lifetime assertions, all original comparison predicates, normal heptatorch.values, explicit pickle_context, Tensor Runtime, HIA and Owner sources are unchanged. The original source/current tree mapping is complete for the dtype package and source directories. Both fixed commits have the identical original route blob.

## Targeted prospective CPython check

The existing source-check step now exercises both real original hook signatures against the complete original bridge, compares its original compiled load code, and checks both original non-bridge module paths. It adds 15 refusals: per hook, decoded text, mutable bytearray, swapped source/name, truncated source, same-size changed source, CRLF-translated source, and an incorrect whole catalogue digest; plus refusal to route the separate pickle kind as an objects hook. The source-only catalogue exposes no native loader; an attempted load raises immediately.

These Python controls were authored but have not been executed in this hosted source review. The complete original check still verifies all source identities, both entire comparator inverses, original observer CodeType equality, and the pending public profile refusal. Existing actual object/pickle cases and expectations were not replaced.

## Exact publication scope

Eight production files change: route.py, check.py, the dtype source contract, its workflow, and the two existing Tensor/Autograd contracts and workflows. The last six files only update complete source identities. All 32 dtype, 52 Tensor, and 57 Autograd steps, checkout references, commands, ordering, process budgets, numerical cases and failure/always-archive behavior remain unchanged. All eight original file modes were independently read as 100644 and are preserved. No new Tensor namespace or implementation is introduced.

The hosted JavaScript construction has 420 checks and records 12 complete edits with whole forward, global inverse and coordinate inverse recovery. The finite source/interface review has 178 checks, including all original signature call sites, source/current Git mapping, strict bytes gates, complete unchanged comparator sources, every affected pin, and retained workflow scope. These results are source evidence; they do not predict success of the next native application.

The input JSON includes every before-image, all changed source derivations, twenty whole unchanged dependencies, actual stderr and its receipt, and six complete original/current directory responses. composition.json includes all eight complete new files and all edit text. The loader re-fetches complete immutable objects, repeats both hosted programs, compares their complete serialized results, and verifies every published production file.

The old failure remains a failure. New CPython, dtype application, Tensor and Autograd qualification require their real workflow and complete result readback. No refs, Python, native image, HIA VM, Torch process, or archived program was executed or modified by this source work.
