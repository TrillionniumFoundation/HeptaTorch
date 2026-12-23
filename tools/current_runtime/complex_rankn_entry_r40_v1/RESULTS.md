# Actual Make execution and entry controls

The published `native3941-complex-reproduce` target completed the full source restoration, native build, original complex32 qualification and paired-client example. Its fixed input index is `e9100c7019e03d1e1aeda9c279de5318f47cc9326f6ca3665d36f6ec29cd9ad1`.

| Executed check | Result |
| --- | --- |
| Complete source/client restoration | 43 native source files, 13 matching client modules, 2 helpers |
| Fresh native build | 41 compilations and 1 link, all exit zero with complete streams |
| Products | All 41 objects and the 14,934,016-byte image match their qualified bytes |
| Original complex fixture | 32/32, comprising 8 owned/empty cases and 24 malformed/stale controls |
| Frozen actual Torch reference | 8/8 cases, 712 fields, exact values and metadata |
| Native protocol | 836 frames, 836 commands, complete saved-wire replay, lifetime pass |
| Paired public example | 2/2 cases, 70 native frames, clean native terminal |
| Entry and pairing controls | All 7 pass |

The actual invocation used `/usr/bin/make --no-print-directory -C /home/qq/HeptaTorch-work/r40-complex-paired-entry-v1/repository native3941-complex-reproduce`, with `HT3941_COMPLEX_PYTHON=/usr/bin/python3` and the pinned compiler/linker from `/home/qq/HeptaTorch-work/r40-node12-end-to-end-v1/toolchain`. The exact argument vector, environment, stdout, stderr and terminal are retained. The Make process exited zero in 16.186 seconds.

The new image SHA-256 is `90b6121074ad3fa688ff45764299b67eecb16d8b33a12dfad85bf6303474d6de`. The actual Make report is 1,253 bytes with SHA-256 `d6a569747daeb39d16fe05a5a47e2417c6e369966af8ec2bb3ed49d7bc8fd238`; its entry report is 35,137 bytes with SHA-256 `bd4cf17eed311c1121f6cc7985de92653a464a2f8e490e6c8d0657af1602ac1d`.

The example constructs a nonuniform complex64 rank-5 tensor and an empty complex128 rank-64 tensor through the ordinary paired client. These examples add no independent numerical cases. The Make target uses the complete frozen actual Torch capture and does not execute Torch.

## Seven controls

1. A wrong entry-index digest is rejected before creating the output.
2. A changed compiler is rejected before execution or output creation.
3. A changed source carrier is rejected before restoration.
4. An existing output directory and sentinel remain unchanged.
5. A relocated image/client/launcher combination runs both public examples.
6. A changed client module is rejected before running the supplied script.
7. The original repository client is observed rejecting rank-5 complex creation with its original `NotImplementedError`, and its native session closes cleanly.

The controls report is 7,098 bytes with SHA-256 `020fb7b8834e7119b107e11092024facea6f96d98b6d2a724633f0ac747e44f5`. The partial `controls-v1` attempt is preserved: its changed compiler file occupied the pathname intended for its second trial directory. The new run changes only the trial directory and artifact filename `changed-compiler.bin`. The entry, fixed inputs and seven expectations are unchanged. All original input bytes and nine recorded physical fields match before and after.

## Restore the recorded evidence

From this package directory:

```sh
python3 -I -S -B restore_evidence.py \
  --inputs-sha256 c9092c3b07fae4e6689ef1d7ee4a830645f3ebce36bc5c6af7222d02ae799d16 \
  --output /absolute/absent/evidence-output
```

The 11 carriers restore 925 members including the manifest. They retain the complete fresh native32 and public-example protocol streams, the full reference fixture, process requests/terminals/stdout/stderr, native build receipt, both client contracts, original and corrected control records, document diffs and the mapping to 86 published dependency blobs. The restore ran successfully, and every restored member was compared byte for byte with its captured input.

The complete product index also binds 216 large or duplicate products that remain outside this compact archive: duplicate native source, native images, object files, link data and unchanged repository resource copies. Their full bytes and nine physical fields were verified during packaging. The published source package and this Make entry reconstruct native outputs; this archive does not embed those duplicate products.

This qualification covers the specified CPU source/client/image combination. The default runtime is unchanged. Full source33/original35/F64-view admission and all seventeen subsystem acceptance gates retain their original requirements.
