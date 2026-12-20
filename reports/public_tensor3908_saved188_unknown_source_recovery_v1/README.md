# Tensor188 interrupted-session recovery: SOURCE analysis

The original execution `g16:244` / `tensor3908-saved188-root-once-01` remains **UNKNOWN**. Root's last visible notification said 20 completed members. This notification is not a complete durable member receipt, terminal, or recovered IO ledger. This package never calls the original loader, codec, member decoder, job-log API, actual blob publisher, GO/START creator, or a ref writer.

## Exact findings

The unchanged complete plan contains 188 members, 51,917,423 expanded bytes and 242 storage-part references. It gives 240 raw-part identities, two raw-part identities are null, and all 242 canonical Base64 lengths are known. It contains no canonical member-part Git identities and no complete member-receipt Git identities.

Two expected content addresses can be derived without reading an actual member or compressed part:

- The 25 empty members all encode to the empty string: Git `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`, zero bytes, SHA256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
- Member 174, the original transport inventory, is already present as complete metadata in frozen `saved/window0_binding`. Restoring exactly 350 original mtime/ctime integer lexemes, sorting JSON object keys, using compact JSON and its terminal LF produces the exact original 136,732 bytes / SHA256 `4a58b2a8eafe097e22bbf915d69822c15813970d5d78210b4c20cf6d3be18c0e`. Its canonical Base64 expected address is Git `cb3c4e9fcea7c5623f96529a7230f3a00b1de563`, 182,312 bytes, SHA256 `7a6779923e6ded53db6b5671d11a3d619744ce939ef91ea64418753eea831807`.

These two candidates cover 26 logical references; 216 other part references remain unaddressed by this metadata. Neither candidate was read or created. Existence would establish content availability, not that this particular interrupted execution wrote or fully verified a member.

All 188 complete member receipts contain the original compressed-byte SHA256 and the inflater's consumed-bit count. The saved plan and complete prior producer metadata contain neither value. Even the empty members therefore have no derivable exact complete-member receipt address under this evidence scope. The original complete ZIP-structure object also includes compressed identities absent from the plan.

The immutable IO creates Git blobs from full content. Its human-readable labels are recorded only in host state and local events; they do not create repository paths or a remote label-to-SHA catalog. The loader's retained snapshot and invocation capture were local. Terminal/failure objects depend on actual IO history and original errors, which are not reconstructible from content blobs alone. The complete original tool returns/throws have not been recovered.

## Minimal safe continuation

Preserve the original UNKNOWN and all old guards. An exact member/structure/terminal/capture locator must come from surviving original complete tool or state evidence; do not guess a SHA or treat a logical label as a path. If Root later supplies such a locator, a separately authorized, immutable GET-only recovery can verify the entire object and then follow its exact subordinate identities. The two candidate content addresses may also be checked under explicit Root read-only authorization, but they provide no accepted skip/resume point.

Without a surviving member/capture locator, the member-receipt recovery remains HOLD. No original terminal or IO ledger is fabricated. Any future execution policy requires a separate explicit decision; this package is not an execution or restart mechanism.

## Replay

Whole-read the fixed `input.json` and `review.js`. Evaluate the complete review source, then call:

```js
await replayTensor188UnknownRecoverySource(input, readSource);
```

`readSource(pin)` returns the complete immutable UTF-8 string for exactly the listed 18 SOURCE/metadata inputs. The replay verifies full Git/bytes/SHA identities, preserves unsafe integer lexemes, and requires the entire 325,195-byte result to equal its frozen expected identity. It performs no actual-object probes or writes.

The fresh replay read 20 complete blobs including program/input, totaling 2,097,288 bytes. All 1,064 SOURCE checks passed, and the result was byte-identical. The initial analysis-only assertion incorrectly looked for `receiver.snapshot()`; the actual loader exposes `{value:receiver.snapshot}`. Its complete failure and one-edit forward/reverse correction are preserved in `history/analysis-predicate-correction.json`. No production source was changed.
