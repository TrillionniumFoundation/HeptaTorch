# Five fixed F32 capacity capsules: whole-function preimage location

This is a read-only source comparison. It does not apply a capsule, rebuild the complete aggregate, run CPython or HIA, or change a workflow, test population, limit, or Git reference.

## Baseline and complete input boundary

The current baseline is the published MODE/POST input a18ec8c5267a73e1429869783f2bbb9c76ab1955 and derivation 0bb4ad2dd7cdbc05b2abda63b0addef6b89de5a2. The five original capsule directories are anchored in the task's fixed main commit b5cb0adeef348ecc49dff14d4d7528124be7fdc0 and current_runtime tree e7826740bf78d739cf73e6ebcac721751b3aeada.

The review reads 74 complete logical inputs, 4,124,030 bytes (72 distinct Git blobs, 4,108,294 bytes): 16 capsule metadata files, 45 complete function endpoints, selected source units and physical parts, and the necessary MODE/Pool/recovery contracts. The six complete MODE units contain 620 definitions. Unit20 is reconstructed from its two exact original physical parts, then checked by all three identities. No other large parent or source archive is reconstructed.

Pool is a separate carry-forward check. Its complete unit19 preserves the definition order and all 104 other function bodies; replacing the complete pool2d body reconstructs the entire after unit and its inverse exactly. The complete source82 descriptor difference is runtime, manifest and unit19 only. This leaves every target in this report unchanged.

## Result

| Capsule / variant | Exact current state | Consequence |
| --- | --- | --- |
| unit16-shrink | Both complete before functions match. | Candidate preimages are available; shares a helper with pure. |
| pure-shared / pure | All four complete before functions match. | Candidate preimages are available; its helper replacement differs from shrink. |
| gather-concat-cfg | Both complete before functions match. | Candidate preimages are available; target names are disjoint from shrink/pure. |
| forward-clone / forward | Three complete after functions and both added helpers match. | Already present; do not reapply. |
| forward-clone / clone | Complete after function matches. | Already present; do not reapply. |
| pure-shared / shared-forward | Six entry functions equal after; its helper is a later 390-byte forwarding body. | Partly inherited and then changed; do not overwrite the later helper with the original 8,114-byte body. |
| pool-dropout-cfg | None of the three target definitions occurs in its complete declared owner unit. | Neither before nor after is located in that owner. This is not a proof of global aggregate absence. |

There are 24 variant rows for 22 distinct names: eight before matches, ten after matches, two exact added-body matches, one divergent body, and three definitions absent from their declared owners.

The common 7,868-byte capacity_f32_elu_celu_gelu_forward_r46_v1 is simultaneously the already-present forward component's added body and the exact preimage of both shrink and pure. Shrink produces a different 12,210-byte body; pure produces a 7,796-byte body. They cannot be chained as complete-body replacements without an explicit composition. Their standalone image savings are not additive.

The current shared-forward helper calls capacity_f32_pointwise_parameter_forward_r46_v1, whose complete body is present in the same fully read unit. This report identifies that later body; it does not qualify its semantics.

## What this does and does not establish

The available groups above have exact whole-function preimages. This does not qualify their caller graphs, effects, import changes, combined module constraints, numerical behavior, native image capacity, or any historical capsule result on the MODE/POST or Pool candidate. Original capsules name different parents, and their qualification remains separate.

All complete endpoint headers were compared. This does not replace a typed or effect proof. The original 14 limits and all test populations are untouched.

## Reproduction

Read replay.js by its complete immutable identity and invoke:

```js
const result = await Function(entryRaw)()(IO, H);
```

IO.read(pin) must return the entire UTF8 string (or an object with raw); H.identity must return blob_sha, bytes and sha256. The entry verifies its fixed input, review program and sealed finding, then compares JSON.stringify(result, null, 2) + "\n" byte for byte.

The complete replay produced 1,356 source-location assertions and the exact sealed findings.json. Reads may finish concurrently, but facts and checks are registered in declared input order.
