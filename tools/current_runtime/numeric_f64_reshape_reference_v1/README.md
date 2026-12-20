# Two new F64 reshape / flatten reference observations

This packet preserves a new, finite PyTorch observation on a direct two-dimensional F64 root leaf. It does not execute a HeptaTorch image or grant any original35, source33, fixed-wheel population or default-runtime qualification.

The two cases separately create `torch.tensor([[1.,2.,3.],[4.,5.,6.]], dtype=torch.float64, requires_grad=True)`, then call `reshape(6)` or `flatten()`, and backpropagate the seed `[1.,2.,3.,4.,5.,6.]`. Both actual results have shape `[6]`, stride `[1]`, `requires_grad=True`, `is_leaf=False`, and `ViewBackward0`. Both report `y._base is x` and the same storage. Each input gradient is exactly `[[1.,2.,3.],[4.,5.,6.]]`.

The actual reference is PyTorch `2.15.0+cpu`, Git version `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, imported from the original oracle prefix's real `site-packages`. This is its own observed identity. The selected interpreter, `torch/__init__.py`, and `_C` files were read completely before and after the observation and retained equal SHA256 and physical metadata. This does not claim that all installed package members were reread.

The interpreter is the existing `/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12`, 32,185,208 bytes, SHA256 `56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574`. It ran with `-I -B`, without an installation operation. Shared reference inputs were not changed.

Unique H durable job `1a293e1df8f-774e-c9f3`, request digest `b681b4ced52d9cb493ceee8b9593c64dbb2a8195796ba7e0934e35beddfa177f`, reached authoritative `succeeded / exit 0` with confirmed terminal publication and complete durable output. The child took 6.138311781920493 seconds, returned 0 and wrote 4,878 stdout bytes and zero stderr bytes. The wrapper's 282 stdout bytes and zero stderr bytes were collected through EOF.

The complete request, controller and executed probe, all six original small files, selected-file observations and full SDK records are preserved. Earlier SSH255 connection errors and the earlier pending-status observation remain intact alongside the later successful terminal. No job was replayed. H file-version metadata and the new local copies are kept separately; old physical identities are not assigned to restored files. Historical `native_executed=false` flags refer to the HeptaTorch target, not to the native code used internally by PyTorch.

Verify every public byte, the complete process receipts, source identity, selected before/after identities, and both complete result cases without executing either target:

```sh
python3 -I -S -B verify.py --output /absolute/fresh-verification.json
```

The new output file must not already exist. The complete numerical observation report is `originals/report.json`, 8,230 bytes, SHA256 `716822c9447e012b405a96d5e578957f80c4bca362ecfc771c4ed2c866c7f1d5`.
