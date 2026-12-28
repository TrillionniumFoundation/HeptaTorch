# Thirty-two getter composition and complete source archive

The combined 25+7 getter transformation passed in 12.145226781 seconds under the original 15-second CPU / 512-MiB / 60-second wall limits. wait4 recorded 10.946222 user + 0.513010 system seconds and 227,428 KiB maximum RSS. V1 exited -9 with empty output; its original request, process records and incomplete inventory remain in the archive. No cause is inferred for that exit.

## HIA source

Twenty-eight local getters forward to canonical getw. Four use the existing object_address and so_uget imports with the exact wrapped offset. Three saturated units replace unused imports; all seven originally saturated units retain 256 signatures. The aggregate retains 4,459 functions and every other 4,427 body. It has 44,228 blocks and 210,797 instructions: 96 fewer blocks and 404 fewer instructions than ef9b. The four offset forwarders add four external call instructions in their seven-owner component.

The converter now scans function headers once and assembles disjoint whole-body edits together. Complete preimage uniqueness, unique declarations, reverse uniqueness and whole-container inverse checks remain. Both edit orders reproduce the same 15,627,348-byte aggregate (SHA-256 `9a7ad540cbfd7c338be8249ae9663ccb3968e232568f787d0c5b594eee05e54a`). Reversing it reproduces the complete actual25 aggregate and the original ef9b aggregate. All seven complete owner inverses passed. Readable changed HIA bodies are in functions/; the entire runtime32.hepta and original records are losslessly archived.

## Offline verification

In a fresh package directory:

```sh
python3 -I -S -B VERIFY.py
```

The default reader completed in 3.497022732 seconds with the original 15-second CPU / 512-MiB / 60-second alarm limits. It checks every byte of 39 archived source/control/process members, the complete seven-owner inverse, both edit orders and all complete reverse transformations. It reads local package files and runs source transformation helpers, without executing HIA, a compiler, a model, or a native image. The historical result is in actual/DEFAULT_READER_ACTUAL.json. A fresh invocation writes DEFAULT_READER_ACTUAL.json at package root and refuses to overwrite an existing run record.

The decoded archive is 17,456,672 bytes. Four delivery fragments concatenate to exactly the original 66-fragment transport. Original raw JSON and large integer timestamps are preserved. The separate seven-owner inverse is byte-identical to the one in commit 28895a1c6deec402eba8c06002f5e501c47fa7ff. Archive preparation, repartition and reader process records are included.

## Integration status

This result establishes aggregate composition and seven-unit source equivalence. The complete 110-file candidate, original full SOURCE gate and original 64-unit native build/resource checks are next. No 32-getter native image size, stack measurement or execution result is claimed. The 25-getter build and machine-readback results in commits 34c85c57e92a2b81c349ef95c7614d1d0da08748 and 5243a3f0a927021ed7d4bc24f74d834d9618c448 remain separate; their qualification is not transferred.
