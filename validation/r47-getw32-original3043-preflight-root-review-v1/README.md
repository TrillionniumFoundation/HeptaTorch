# Getter32 complete original3043 preflight

This records the original complete 3043-case controller's preparation for both canonical and matching clients on the getter32 source and native image. It is a preflight result; it contains no completed native numerical result.

The immutable [93-file actual archive](../r47-getw32-original3043-actual-preflight-v1/) contains 4,963,936 bytes. The controls are the exact 39 files published in e1659806021eee117da96a6e752cd538241e7299 under `tools/current_runtime/getw32_original3043_controls_r47_v1`.

## Actual results

| Gate | Result |
| --- | --- |
| Frozen control materialization and Python AST/control verification | PASS, 39 whole files, 0.166233143 s |
| First canonical prefix | FAIL, 0.115521592 s: one absent historical controller |
| Exact missing-input recovery | PASS, 34 direct-input census, only the one missing file created from frozen bytes, 1.281236309 s |
| Canonical prefix after recovery | PASS, 22.280914546 s |
| Matching prefix | PASS, 19.849976619 s |
| Dedicated operator preparation | Both original tasks prepared; neither preparation executes native code |

Both successful prefixes retain all 3043 ordered case IDs, all 13 original functions, and the unchanged 9,567-byte numerical/Owner/replay tail. They read 684 pinned inputs each, including the complete source82 and both client14 sets, original65 cold records, and recomputed full64 stack paths. The source index is 37,985 bytes / `9f517e52a81604fb7284a33b7626accece58b1018b37e36ceab34a57b6705b59`; the native image is 16,732,160 bytes / `b816ee7fe2e66f1ee99fee671d94ef4f89248a4dc445f69e063d5b58a80d036b`.

## Independent review and byte identity

The root review read all 93 Git blobs in full, checked each Git object ID and whole-file SHA256, checked the manifest's exact 91-file set and lock, and decoded the complete 1,861,398-byte control transport back to all 39 previously published controls. It independently reversed every prefix request/projection change, the preparation runner changes, and the prefix output-directory revision. The failed first prefix and its process records are retained.

Twenty-one prefix output files use a documented transport method: the exact frozen Python serializer was reproduced and each resulting complete byte string was checked against the original physical file's complete SHA256 and size. Their original byte strings are stored here without normalization. Other actual reports and process records were fully read. All original nanosecond and unsigned-integer JSON bytes remain unchanged; parsed review objects do not replace them.

## Scope and resource contract

Preparation and recovery use the original 180 s / 2 GiB POSIX bounds. Prefix checks use 600 s / 4 GiB POSIX bounds. The prepared native runs retain 1200 s / 4 GiB, the original 128-case batch size, 30 s native timeout, and 10 s replay timeout. No native result, historical344/544 qualification, or full-PyTorch parity is inferred from this package. Native actual results have separate receipts and must pass their complete original suite.
