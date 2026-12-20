# Original 76 cases: NG3951 native getter transport evidence

This additive package preserves the complete historical execution of all 76
original cases on the NG3951 image. The four frozen suites passed 26/26, 32/32,
14/14, and 4/4 cases, with 481,580 assertions and 82,765 actual request/response
frames. The H process `1a292a7b918-774e-bebd` finished with exit code 0, complete
and durable stdout (1,889 bytes), empty stderr, and both stream EOFs.

The original comparison readers, reference populations, comparison assertions,
and numerical expectations remain byte-identical. No new Torch reference was
sampled for this run. The native image and HIA source were unchanged by the
observer adaptation.

## The two observer adaptations

The exact appended observer adapter records two existing native behaviors:

* An omitted mode in observational `Native.one(13, token)` maps to the existing
  lazy-refresh mode 1. Explicit modes and commands issued through `Case.issue`
  retain their original meaning.
* An observational gradient getter whose returned public gradient already exists
  balances the native acquire with one native release. Every owner byte is checked
  before acquisition and after release. The original singleton assertion remains
  intact. Successful native steps replace the owner mapping; adjacent successful
  mappings differ, while all original refusal pointer assertions remain unchanged.

`evidence/start-and-derivations.json` contains the actual staged source payloads
and the exact two-insertion inverse of the original runner. The complete observer
prefix, original comparison sources, all frozen references and probes, all 31
source/object pairs, nine getter functions, and two owner functions are retained.
The pure verifier checks whole-source inverses and complete byte identities.

## Complete preserved population

The sealed archive contains 5,048 logical original files totaling 553,256,661
bytes, represented by 4,013 distinct content objects. It includes each original
source, input copy, report, process receipt, raw request/response stream, owner
snapshot, metadata journal, gradient-acquisition journal, and final attempt
record. Every original logical path, byte count, SHA-256, mode, and recorded
physical identity is present in the immutable manifest.

| Object | Bytes | SHA-256 |
| --- | ---: | --- |
| Transport XZ | 11,658,084 | `c3a962002cd0c7daf519d93779d39a91f1913255265173555e3981071e36c7b6` |
| Original XZ | 20,153,128 | `16b9164bc1d8648d2c0cb3d697fdf155ad00f99f3cfeb5cb8f34ccbeadd79c05` |
| Entire raw tar | 194,129,920 | `a44f2fc3f83ed5c36f0a7430f4a772040175c7af58c7ed8de7bbd0a2ba9f2de9` |
| Original manifest | 2,927,466 | `8aa58779f90c95de8be9fa240aec049a357ffe7b6169d5c14bec8714299d8a4a` |

All 243 transport parts were read completely from H, checked as canonical base64,
and independently read back from their complete Git blobs. Reconstruction of the
original XZ uses the exact raw tar bytes and CRC64 XZ preset 1; the original
20,153,128-byte archive must match byte for byte.

## Restore and verify

From a checkout containing this directory, run:

```sh
python3 -I -S -B tools/current_runtime/original76_ng3951_v1/recover.py \
  --index tools/current_runtime/original76_ng3951_v1/transport-index.json \
  --output /absolute/path/to/a/new-original76-recovery
```

The output directory must not exist. Python standard-library modules are used.
The command restores complete file bytes and modes into a fresh directory; it
never writes to the historical absolute paths. Every restored file receives a
new physical identity, which is recorded separately from the historical one.
The reader forbids native subprocesses and Torch imports.

The verifier checks every frame in each of the 76 recorded sessions, complete
owner snapshots and reference-word balances, metadata mode mappings, all original
input copies, exact original command lines, every terminal, and all aggregate
counters. Historical mapping checks are bound to the exact executed helper and
zero-exit process; the reader does not pretend to observe old process mappings.

## Independent complete recovery

A fresh complete recovery passed under a 256 MiB address-space limit in 36.97
seconds, with exit code 0, complete stdout/stderr, and no stderr. It verified the
exact raw tar and original XZ, all 4,013 unique objects, all recorded evidence,
and all 5,048 restored file bytes and modes. Every restored file has a separately
recorded new physical identity.

The reader decodes the raw tar in chunks of at most 1 MiB, without writing a raw
tar copy. It verifies the 188,152,018-byte unique-content set before expanding
logical duplicates, then retires each temporary content object only after all
corresponding logical files pass their complete byte/mode readback. The verifier
source remains the same 37,018-byte file used by the bounded diagnostic.

The complete recorded-evidence proof checks 2,589 original owner blobs (a total
of 1,121,120,848 decoded bytes), 5,193 owner observations, 14,070 metadata getter
frames, 626 borrowed-gradient calls, 262 balanced acquisitions, 364 unchanged
borrowed calls, and 888 successful mapping handoffs. The detailed case proof is
80,456 bytes, SHA-256
`55f62057669e9837f0b39230a3c8b6d9d9e9854f386b4b92082a45f343292e6e`;
the complete verification report is 4,179 bytes, SHA-256
`b1c7de2e05cb5485f5164fa6da234ba8f17f602b4d43851d92f99f7b4115c71a`.

All 53 emitted metadata and durable-mirror files are sealed in
`actual-independent-recovery-v3/`, with full member bytes, modes, and physical
identity records. To restore that complete metadata archive independently:

```sh
python3 -I -S -B tools/current_runtime/original76_ng3951_v1/restore_metadata.py \
  --index tools/current_runtime/original76_ng3951_v1/actual-independent-recovery-v3/metadata-index.json \
  --output /absolute/path/to/new-original76-metadata
```

The same helper accepts `recovery-attempts/attempt-02/metadata-index.json`. To
protect reports against a temporary-filesystem reset during a new main recovery,
add `--evidence-output /separate/fresh/durable-directory` to `recover.py`. Each
metadata file is compressed, read back, and journaled there when created.

## Failed recovery attempts remain visible

The first recovery was terminated with exit 137 before emitting a manifest or
final report. The second recovery rebuilt the exact original XZ and restored and
read back all 5,048 files, then its verifier process was terminated by signal 9.
Neither attempt is a successful complete evidence verification.

`recovery-attempts/attempt-01/` preserves the first emitted files, source, index,
and terminal. `recovery-attempts/attempt-02/` preserves all 25 emitted metadata
files in a fully checked archive, its actual terminal, and the subsequent
retirement record. Before retiring only the newly restored duplicate files,
every byte, mode, and recorded new physical identity was checked again. Their
content remains exactly recoverable from the complete historical archive.

A subsequent 256 MiB diagnostic passed with peak RSS 141,452 KiB. Its full
controller, stdout, and terminal survived a later execution-environment reset;
its temporary output files did not. This custody gap is recorded in
`recovery-attempts/bounded-probe-before-reset/`. The final fresh complete recovery
produced the exact same verification and per-case proof bytes, and all of its
emitted metadata was persisted and sealed. This does not recreate the lost
diagnostic physical identities or turn its incomplete custody into a complete
archive.

## Qualification boundary

This package verifies the finite historical original76 execution. Restored copies
receive no numerical qualification from that old run. It does not establish the
complete 33-stage source gate, complete original35 qualification, default runtime
promotion, or completion of the PyTorch rewrite. Those flags remain false.

The bound historical projected source is
`0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`;
the native image is
`866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac`;
the complete 48,246-byte actual build report is
`872bee9770de02a9713d53b165525298c06df0256aedf968400be30dea3f72b0`.
