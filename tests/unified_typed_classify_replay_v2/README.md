# Complete classification replay, recovery census revision 2

The common2678 native gate completed all 731 cases and 2,193 literal Torch comparisons, including 21 genuine allocation failures and 21 successful smaller-request recovery calls. The original native report is 523,857 bytes, SHA-256 `e85c33580210f2ff3aa000917612b1748773729e3a1e29ef4f0b7321e437d797`.

The first pure reader failed because it equated the number of recovery records with the number of calls. The resource producer emits **seven records × three successful actions = 21 calls**. That failed pure execution remains at `common2678-classification-replay-v1`; the seven native producer files and all original native/reference evidence remain unchanged.

This adapter reversibly derives the entire frozen first reader (`d915124ee00bc64d50459e7e6c3d01ef99200b3ad11ff4584dcc723dae164f42`). It makes two changes:

- The recovery aggregate requires exactly seven records, three successful calls with zero errors in each record, and a sum of 21 calls equal to both original reports.
- The complete before/after source census also includes this adapter's own physical file.

Every original per-action wire, numerical, descriptor, Owner, graph, resource, CAS, hash, CRC and EOF predicate is unchanged. The reader still requires the explicit whole native report SHA-256 and reruns all 731 cases / 2,193 calls from retained original observations. It cannot launch native or Torch. Its workspace, 50 MiB output and 768 MiB address-space limits remain unchanged.

**The complete v2 replay passed.** It independently consumed all 6,599 frames, 9,267 physical Owner observations and 6,477,855,408 logical Owner bytes, with every original input and producer unchanged. The complete report is `common2678-classification-replay-v2/report.json`; the [public completion receipt](../unified_typed_classify_v1/evidence/pure-completion-v2.json) records its full identity. The failed first run remains failed.

Use the complete invocation in [the common2678 gate README](../unified_typed_classify_v1/README.md), with this `replay.py` and a fresh output/temporary directory. A passing result from the failed first reader is never inferred or transferred.
