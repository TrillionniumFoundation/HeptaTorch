# Complete archive recovery

The transport contains all 129 selected originals: 28,157,491 bytes in 105 unique content blobs. The single CRC64 XZ archive is 3,193,592 bytes, SHA-256 `7f8ab0ee97799d28a5097aae10387855e7f956c318066aad91108e581947e35a`. Its manifest retains every original path, full byte hash, mode, and seven-field physical identity. It includes the whole HIA aggregate, actual restored native image, original build report, transport sources, frozen source intent, earlier full failure reports, both diagnostic versions, and their complete emitted files.

From this directory in a clean checkout, run:

```sh
python3 -I -S -B recover.py --index transport-index.json --output /fresh/diagnostic-recovery
```

Choose an output directory that does not exist. The reader verifies all 65 transport parts, the complete XZ stream and CRC, its complete decompressed tar identity, the closed content inventory, and every restored byte and mode. It records new physical identities without treating them as the historical execution identities.

The independent stored-byte replay checks all 92 request/response frames from the 8 successful diagnostic sessions, all 28 complete native-owner snapshots, and 108 complete descriptors containing 9,072 words. It extracts the unchanged `Memory` class from the frozen observer and compares every reported field with the restored owner bytes. It also rechecks the complete 11 HIA function bodies against the whole aggregate. The 8 failed predecessor sessions retain all 42 emitted request/response pairs and their explicit failure reports; their transient owner reads were never materialized and are not claimed as recovered.

The recorded independent run completed with `PASS_COMPLETE_RECOVERY_AND_STORED_BYTE_REPLAY`. The report, full physical ledger, stored-byte replay report, and complete controller terminal are in `independent-recovery/`. Recovery executes no native image, Torch process, compiler, or original76 numerical runner. It establishes complete recoverability and verifies the recorded diagnostic observations. Original76 qualification belongs to root's separate complete 76-case successor run; the final 33-group source gate and original F64 qualification remain separate.

The original probe sources retain their historical absolute input paths. This recovery command does not rewrite or rerun them. A future new native execution must explicitly bind its own restored paths and new physical image identity.
