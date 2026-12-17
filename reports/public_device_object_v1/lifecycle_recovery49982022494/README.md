# Actual DEVICE lifecycle callback and reader correction

The successful saved-artifact recovery `49982022494 / 154065107439` confirms the original invalid-descriptor callback returned **42949672960 (`10 << 32`)**. The original failed run `49965674785 / 154011397760` remains failed. Its pure lifecycle reader expected `1 << 32`, although the unchanged HIA property function and C header specify status 10 for this descriptor error.

## Exact observed record

The second native callback stream contains the control at operation 30, record 519, byte offset 29064. Its seven little-endian u64 words are `30, 519, 4, 18446744073709551615, 0, 0, 42949672960`. The complete raw 56 bytes, decimal strings, source bodies, and stream identities are retained in `actual-invalid-descriptor-diagnosis.json` and the full callback hex files. BigInt decoding avoids rounding the invalid descriptor.

All **686 callbacks** were independently reconstructed: 120 first-native records (6720 bytes) and 566 second-native records (31696 bytes). Both SHA-256 identities match the original member identities reported by the authenticated recovery. All **39 operation rows** and six state events are retained. The original before/after cursors account for every callback after the two initial registration records, with no skipped prefix or suffix.

## Source correction

Only the lifecycle control expectation changes from `value == 1 << 32` to `value == 10 << 32`. The source ledger updates that file's complete identity. The workflow updates the lifecycle/source-ledger pins; its 31 ordered steps remain, and 30 step bodies are byte-identical. The complete workflow inverse ledger receives the corresponding pin edit. No HIA function, C adapter, native producer, public input or outcome, lifecycle operation, Owner/lifetime predicate, fresh-output rule, resource limit, or child deadline changes.

The four complete original/current texts and their exact forward, recorded-position inverse, and global inverse are saved in `complete-reader-repair-source-inverse.json`. All ten inherited whole-source inverses and 63 protected definitions remain exact. The current 191-entry workflow inventory closes over the corrected source ledger.

## Complete retained evidence

This directory contains the recovery and original run/jobs/artifacts responses, both complete official job logs, every JSON stdout line with its original spelling and line index, both full callback streams, every lifecycle operation and state event, and the complete recovery report. The raw JSONL files preserve unsafe integer text without JSON number reserialization.

The recovery also prints 28 argument differences per capture. All 56 are the process-local addresses of the exact memoryview inputs already handled by the unchanged object reader. Their complete raw lines are retained; all other argument fields, non-traceback outcome fields, and snapshots agree. This correction adds no comparator exception or normalization.

## Scope of this review

The recovery is an actual successful read-only CI job. This agent fetched its full official output and independently decoded and hashed the emitted bytes using JavaScript. It did not download or open the original multi-gigabyte ZIP/TAR itself; whole archive membership, CRC, and EOF verification are attributed to the official recovery report. No Python, compiler, native application, or Torch execution was performed by this agent, and the corrected reader has not been executed here. A fresh complete DEVICE workflow must qualify the correction. Public qualification remains **HOLD**; no previous failure or ancestor result is promoted to a new runtime PASS.
