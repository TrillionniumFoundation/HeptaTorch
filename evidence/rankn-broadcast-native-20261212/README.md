# Actual native checked rank-N broadcast iterator

The unchanged HIA broadcast iterator passed all 109,076 existing arithmetic
cases and 43 added native packet controls. The actual result includes 16,839
successful offsets and 92,237 arithmetic refusals. All 214 native batches
completed with exit 0, stdout/stderr EOF and empty stderr.

| Identity | SHA-256 |
| --- | --- |
| Original broadcast HIA body | `04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa` |
| Complete nine-function source | `4b2a2b6551eb9f5349e707cc55799a5f6cb69f29c08f8f130dc52225d7c8e2f4` |
| Native executable | `df1d9fd06401b22e21925b28808b697dd67f9692c0f536b8376924a97773cb57` |
| Exact original arithmetic case/reference source | `b082aa924c08deb8da03ce00b835f30eb627850f16a95198400c4e49e9fc0934` |

The [builder and harness](../../tools/current_runtime/tensor_rankn_broadcast_iterator_v1/native/README.md)
use six unchanged HIA memory helpers from the fixed complete 1317 source.
The [native qualifier](../../tests/rankn_broadcast_iterator_native/qualify.py)
uses every original arithmetic case without interpreting HIA. The independent
reader decodes all raw frames and computes coordinates using unbounded suffix
products, separately from the HIA backward quotient loop.

All **109,119 frames / 54,247,105 raw transport bytes** passed independent
replay. Accepted packets retain every geometry byte; malformed packets expose
only their fixed error header. The arithmetic-only scope remains explicit:
Tensor ownership, general operators and full PyTorch compatibility are separate.

## Complete retained execution

The three raw continuous archive parts reconstruct an **8,688,604-byte** XZ
archive with SHA-256
`ec2ff35e2c822c6265aa7d4b95feb27ce252872f68a0ee1a1f2c23702c73a885`.
Its 664 complete originals contain 49,389,255 file bytes: every native request
and response, every per-case result, all process receipts, the native build's
complete module/object/executable and tool stdout/stderr, and exact executed
test sources. The fixed external compiler/linker binaries and complete 1317
aggregate are identified build inputs and are not duplicated in this archive.

```sh
python3.12 -I -S -B evidence/rankn-broadcast-native-20261212/restore.py \
  --output /absolute/new-broadcast-records
python3.12 -I -S -B tests/rankn_broadcast_iterator_native/replay.py \
  --directory /absolute/new-broadcast-records/qualification
```

`manifest.json` binds every part and every original's path, size, mode and hash.
The archive has already been restored and checked in a new directory; its
complete replay result is preserved in `archive-replay.json`. The full target
remains unclosed, and canonical runtime selection is unchanged.
