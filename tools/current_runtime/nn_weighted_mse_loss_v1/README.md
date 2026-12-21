# Weighted F32 and bounded unweighted F64 MSE

This packet preserves the complete native/source history and its unique frozen references. Public readers restore complete bytes and replay recorded requests and responses; they do not execute native code, Torch, compilers, or linkers.

## Final finite qualification

| Population | Cases | Sessions | Frames | Client |
| --- | ---: | ---: | ---: | --- |
| Weighted F32 MSE | 173 | 173 | 23,218 | Final twelve modules |
| Unweighted F64 MSE | 93 | 93 | 8,426 | Final twelve modules |
| Existing current regressions | 308 | 309 | 38,571 | Final twelve modules |
| Frozen layout diagnostic | 9 | 9 | 309 | Final twelve modules |
| Historical numerical regressions | 163 | 163 | 15,532 | Six separately frozen eleven-module clients |
| Total | 746 | 747 | 86,056 | Client populations remain distinct |

The four current-client populations total 583 cases, 584 sessions, and 70,524 frames. All five populations bind shared image SHA256 a6e783711df54c982d4340786de1ef3056c2db403efbea4e3984435aab76f31a. The final functional module is 10,040 bytes / 732c3e357b6c473c5b5d8966642db8a9397090e8382a47851d97c8e6897798ee; Tensor is 53,911 bytes / f7aefc3f38d77a262c221a2b4c2ceba158d0046471f77d81025cd04b638d0868.

Weighted F32 MSE composes owned native subtraction, square, multiplication, and reduction; mean divides by weight.sum(). Identical input/target handles receive a real native clone. Weighted inputs have rank at most four and weight shape equals input shape. Dedicated unweighted F64 MSE supports ranks zero through four and at most 256 input, target, and broadcast elements.

## Original failures remain visible

The 21 historical runs replay 2,253 cases and 246,703 frames. Weighted baseline/v1/v2/v3/v4/v5/v6/v7/v8 passes remain 0/156/160/163/163/167/173/173/173 of 173. The square-only v4 also retains its real status-9 regression in diagnostic9; equal 7/9 aggregate counts do not erase the changed failure.

F64 baseline/composite/dedicated/owned-alias/inverse-layout/shared-old-front/final-v8 passes remain 1/23/84/87/93/93/93 of 93. The first dedicated compile failed with duplicate SSA and has no invented numerical capture. The first two F64 captures originally lacked separate wire directories; their first pure replay uses the original native frames explicitly.

Original F32 exact-word and F64 pre-frozen four-ULP policies are unchanged. Signed zero, infinity, NaN class with raw payloads, warnings, metadata, Storage/Version, ownership, cleanup, exceptions, and three backward traversals retain their original checks. Axis093 original-policy 121/122 with exit 1 and corrected-policy 122/122 both remain. The historical RNG18 custody gap remains open.

## Source products and custody

Readers independently verify the weighted-core 218-input and shared-image 290-input closures: 31 units, 32 cold processes, 66 products, and 14 unchanged limits. Shared source has 11 changed existing functions, four additions, 3,830 unchanged functions, and 33 whole-function moves. The count 29 describes non-support units. Complete runtime/unit/manifest inverses remain checked. Shared external relocations are 32,755 with headroom 13. Historical physical identities and new restored-copy identities are separate.

All 32,703 scientific files / 1,834,737,487 bytes are restored and mode-verified. The 8,521 new atoms total 505,444,902 bytes. The 8,206,812-byte archive (SHA256 df8933211c356584f8be301a4ce6d84347c98cb17fa81abad31f8faccfd6f4c8) uses 183 pinned base64 parts and pinned ancestor records. Complete history plus final regressions executes 2,724 cases / 2,725 sessions / 300,806 frames, including preserved historical failures.

## Public entry

First restore the published axis_copy_mse_integration_v1 ancestor. Its manifest is 4,234,555 bytes / d9e0771966963b960133086c9abf645407b346df0b853da3a5aacdf4f0a8dab9, namespace tree 4ef5d83a44e2e31b195c8802520e36242d70bc15.

~~~bash
python3 -I -S -B tools/current_runtime/nn_weighted_mse_loss_v1/run.py \
  --joint-restored /absolute/joint-entry/restore/restored \
  --joint-manifest /absolute/joint-entry/restore/manifest.json \
  --output /absolute/absent-weighted-f64-entry
~~~

Raw operator SDK routing envelopes remain in separate private custody. The exact scientific inventory originally under a directory named private is an explicitly pinned metadata-only exception; it contains no operator SDK envelope.

This finite packet does not close the full PyTorch rewrite, promote a default, or establish source33/original35 qualification. Other losses, broader shapes/dtypes, capacity work, and remaining blockers need separate evidence.
