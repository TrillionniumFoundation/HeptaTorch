# Cumulative F64 and complex rank-N HIA candidate

This package adds the six original complex construction, geometry, view, addressing and fill function changes to the fully qualified R41 F64 runtime. The other 3,958 complete function bodies remain unchanged. The paired client keeps the entire v18 `_tensor.py`, including its self-multiply handling, and applies only the original two-line complex literal guard removal in `_rankn.py`.

## Verified source checkpoint

The static `apply.py` consumes the complete v18 source tree and creates a separate complete candidate tree. Its actual forward and reverse executions reproduce all 46 source/tool files byte-for-byte. `frontend_apply.py` similarly reproduces all 13 complete client modules in both directions. The source and client indexes are included, as are the full six-function before/after texts and unit layout. See [RECOVERY.json](RECOVERY.json), [source roundtrip](evidence/source-roundtrip-recovery-r2.json) and [client roundtrip](frontend-roundtrip.json).

```bash
python3 -I -S -B tools/current_runtime/rankn_f64_complex_joint_r41_v1/apply.py \
  --basis "$PWD/build/source-v18" --output "$PWD/build/source-v19-complex"
python3 -I -S -B tools/current_runtime/rankn_f64_complex_joint_r41_v1/frontend_apply.py \
  --basis "$PWD/build/rankn-f64-self-mul-client/heptatorch" \
  --output "$PWD/build/rankn-f64-complex-v19-client"
```

Both output directories must be absent. Add `--reverse` with the generated tree as the basis to reconstruct its complete input. The source basis is produced by the existing R41 F64 static application after the original capacity source restoration.

## Recovery identity

The previous execution volume was lost before its v19 raw evidence and source package were published. The aggregate HIA runtime is recovered exactly (`d74470e6a7f7213839935413eea7a3fd8d64b213e4b029195f957b040c977eee`). The original unit layout metadata was not recovered, so this release uses the explicit `recovery-r2` manifest (`5d6b5b280cc218f4f436da33b3f06a56f211b9958e5fda2cbd01e5b5781ac3f0`). The frontend generator is also explicitly reconstructed; its complete 13-module before/after identities match the original.

The candidate retains 3,964 functions, 42 compilation units, all fourteen original compiler/linker limits and a static census of 32,764 external calls. Native cold-build and same-image semantic qualification are being completed separately; this source checkpoint does not claim those outstanding gates. The complete original numerical, lifetime and replay populations remain required. The default runtime and whole-PyTorch acceptance gates are unchanged.
