# Combined scalar64 options, F64 parameters and public tensor inspection

This component composes the complete 3730-function binary64 option-owner stage, the 3708-function F64 parameter stage and the 3710-function explicit inspection stage into one complete 3748-function source. Every stage is bound to its full input digest. The inspection legacy aliases preserve the entire preceding scalar64 dispatcher by declaration rename, so `HTORCH03`, `HTOPT064/version1` and `HTINSP01/version1` coexist.

## Actual result

The full final source is 12,067,234 bytes, SHA-256 `be923898cedf863bde4cc38f274598d09a1befc28dcf74cc7589061ca192ac19`. Static Owner reachability preserves every reachable complete function and its original order, producing 3547 functions / 10,952,002 bytes, SHA-256 `59a98317a91e5d020c42843dd7e295a6bf775a7db41bbfcd0d773d6e8bb2923a`. The complete removed bodies and order reproduce the full source exactly.

Both cold builds produce the identical 12,734,464-byte native image, SHA-256 `998fe0299ee6c817db12fac8ea9a889f733ca380345fd4b7717a74f5096a7a15`. All 64 complete source, object, manifest, linker-request and executable products match. The source partition has 30 units and 30,451 external call sites under the unchanged 32,768 linker capacity. The largest actual object is 1,008,648 bytes under the unchanged 1,048,576-byte limit.

| Component matrix on this exact image | Actual result |
| --- | --- |
| Original F32-parameter binary64 configuration/lifecycle stream | All 9748 frozen requests executed; all 1,277,184 reply bytes identical |
| F64-parameter binary64 configuration/lifecycle matrix | All 256 configurations and 9748 frames passed; exact option words, lazy state, group growth, refusal behavior, retained-gradient zero/clear/drop |
| Public inspection ABI matrix | All 156 cases passed across six dtypes and ranks 0–64, including dense, hole/offset and empty-storage layouts |
| Independent fixed Torch leaf/reference matrix | All 16 graphs / 56 snapshots passed, comparing all 12 declared public fields |
| Combined inspection execution and exact replay | 172 cases, 7836 frames, 24,188 checks; all requests and responses consumed |
| Fresh end-to-end portable reproduction | All nine phases exited zero; both builds and all three public matrices passed again |

Every process in the successful portable reproduction completed with exit 0 and both EOFs; final stderr was empty and all bound source/native/reference inputs remained unchanged.

## Lifecycle correction

The first combined component exposed 33 failures when releasing the public base of an F64/F16/BF16 view at rank 0–4. Diagnostic-only error tags, observed through the ordinary public protocol, traced these to `typedclone2711_previous_tensor_row_release` and `halfgraph2914_previous_tensor_row_release`. Their constant-leaf path counted incoming gradient edges while the node was held by an ordinary view.

`fix_typed_view_lifetime.py` routes those existing non-gradient retainers through the existing mixed lifetime handler. It changes two complete function bodies; 3746 others remain byte-identical. Gradient census, geometry, identity, storage/version and global audit implementations remain intact. Complete before/after bodies reconstruct the full preceding source. All 33 original failing cases pass without changing their expected behavior.

The original leaf consumer also used opcode 17 (view) for its declared clone graphs. Its successor uses the public clone opcode 18. All original Torch inputs, graph shapes and expected fields remain unchanged. The full failed observations and the exact test-source inverse remain in the archive.

The first native partition failed because its final unit exceeded practical object emission capacity despite fitting source-level counts. Both isolated half-units compiled. The successor adds a conservative 7000-assignment planning ceiling and retains every original compiler/object/linker limit. The failed full-unit source, output streams and isolation products remain archived. An earlier private-base candidate did not repair the 33 failures; it is retained only as failure history and is absent from the final production source.

## Reproduce

The complete archive contains all input sources, the frozen toolchain, the complete production package, every actual build/request/response and the retained failures. Its five ordered binary parts fit the Git tool transport limit. `reassemble_archive.py` verifies each full part and the final 27,032,124-byte archive (SHA-256 `210d6dbd7c4da49ebf27c4ee294016809ee57501cb642a4b57880a438258a2ee`) before the separate unpack step. The archive has 7,325 complete file entries and was independently restored successfully. Reassemble it into a new file, restore into a new directory, then run:

```sh
python3 -I -S -B reassemble_archive.py --index evidence/archive-parts.json --output /absolute/complete-primary-combination-v1.tar.xz
python3 -I -S -B unpack_archive.py --archive /absolute/complete-primary-combination-v1.tar.xz --output /absolute/restored
python3 -I -S -B /absolute/restored/package/reproduce.py --inputs /absolute/restored/inputs --compiler /absolute/restored/inputs/toolchain/stack-module-compiler --linker /absolute/restored/inputs/toolchain/stack-linker-session --output /absolute/new-reproduction
```

The immutable source package constructs the complete source first, then projects, partitions, builds twice, compares all products and executes the three complete public matrices. Its full end-to-end command was actually executed successfully before publication.

## Remaining scope

Binary64 option ownership now works with F32 and F64 parameters in one native service. Arbitrary binary64 Adam/AdamW arithmetic is still unimplemented: a wide-option STEP is explicitly refused before mutation. Persistent ownership here means across native requests, not a disk checkpoint/state_dict implementation.

`HTINSP01` returns dtype, element width, incarnation, leaf and view metadata. Complete Storage serialization remains open. These component results do not replace the original cold-custody/Owner fourteen-field or original35 regression gates and do not qualify GPU or the full PyTorch API. The full rewrite acceptance remains HOLD; no declaration, derivative or subsystem is promoted by this report.
