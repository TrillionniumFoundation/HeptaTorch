# Complete successful CI output archives

These archives retain original outputs from two independently completed jobs. Restore them with the checked-in helper:

```sh
python3 -I -S -B tools/current_runtime/current110_ci_evidence/RESTORE_COMPLETE_CI_EVIDENCE.py \
  --manifest tools/current_runtime/current110_ci_evidence/run52866809220/MANIFEST.json \
  --output /tmp/heptatorch-reference-output-review

python3 -I -S -B tools/current_runtime/current110_ci_evidence/RESTORE_COMPLETE_CI_EVIDENCE.py \
  --manifest tools/current_runtime/current110_ci_evidence/run52867414311/MANIFEST.json \
  --output /tmp/heptatorch-application-output-review
```

Each output directory must be fresh. The helper verifies every encoded and decoded chunk, the complete archive digest, all ZIP member CRCs, the exact complete member inventory, and every original member SHA256. It writes no files outside the requested fresh directory and executes no archived code. Original numerical JSON bytes and integer words are retained unchanged. The original CI inode and timestamp records remain historical observations; restoring bytes does not create a new runtime qualification.

## Independent complete reference environment

[Run 52866809220](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52866809220), commit `effc351363aeec4c88e626540951bc9f67d23648`, successfully rebuilt official CPython, completed all 37 stdlib module checks, verified 11 fixed wheel/RECORD inputs and 12 installed distributions, and read all 12,567 immutable Torch files (751,277,549 bytes).

The archive contains 103 whole reports, streams, proofs, fixed inputs and root readback records (13,898,185 uncompressed bytes). The original 20,839,652-byte official CPython source archive was downloaded and fully verified separately; its exact URL and SHA256 are in the manifest. All four original compressed proofs were fully decoded with single-stream EOF, Adler32, size and digest checks, including the 60,895,843-byte complete environment JSON. No Torch numerical operations were executed in that environment-preparation job.

Archive: 9,640,134 bytes; SHA256 `50b24cfb126578deb984572de4a02d6e0c35e5e30c9034d1126c1e5929f894a4`.

## Complete current110 application execution

[Run 52867414311](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/52867414311), commit `c6a2d3d08789d910a992d8993f14ee7a1cb6f20b`, rebuilt all 64 HIA objects and the linked image in the original 65 processes, then completed the full machine/stack check and three application groups:

| Original population | Actual result |
| --- | --- |
| Default-output API112 | 112/112, including all 18 complex cases and both method/function outputs |
| Copy112 | 112/112 exact original comparisons, all 448 raw version refusals |
| Fixed208 | 208/208 exact original comparisons |

Root verified all 10,461 original Actions ZIP members and their CRCs (369,306,813 bytes), then checked the entire 801 + 3,857 + 5,131 application output inventories. Both original pure comparators were executed again on the actual captured outputs; all 320 comparison case records and predicates matched the original results. All 1,364 Owner XZ streams were fully decoded and their original raw hashes checked. Both original Owner cleanup and complete wire-replay predicates passed for all copy/fixed cases.

The preserved archive includes all three entire application directories, original machine and 65-process reports/streams, test logs, complete artifact inventory, and the root comparator/readback records: 9,942 members, 188,632,352 uncompressed bytes. Compiled images, objects and repeated source trees remain identified by the original full Actions artifact and the committed source/build inputs; this archive does not duplicate those bulk products.

Archive: 15,064,523 bytes; SHA256 `b74ae4011a5660743810dccfd5b93db3001b0d91bbafa61e492ebee2590a61c9`.

Both archives were actually restored in full by the helper before publication. These are finite environment/application results. The distinct complete SOURCE, original32, SGD/lifecycle, both original3043, genuine reference/native975, and all full PyTorch contracts retain their separate acceptance requirements.
