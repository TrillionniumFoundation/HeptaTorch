# Complete 3935-function source basis

This packet restores the exact HIA basis consumed by the Node12 and sum source-to-native entries. It contains every byte of the aggregate runtime, complete manifest and all 40 compilation units. The source is the 42-file source subset of the published [F32/F64 fill union contract](../f32_f64_fill_joint_source_r40_v1/contract.json). The public source history and its complete function deltas remain in that namespace.

## Restore offline

Use isolated, unoptimized Python and an absent absolute output directory whose parent already exists:

```sh
python3 -I -S -B tools/current_runtime/source_basis3935_r40_v1/restore.py \
  --inputs-sha256 INPUTS_SHA256_FROM_PUBLICATION \
  --output /absolute/new-3935-basis
```

The output contains `tools/current_runtime/source/` and `restore-report.json`. Pass the output root as `--basis` to [the sum entry](../sum_end_to_end_r40_v1/README.md) or [the Node12 entry](../node12_end_to_end_r40_v1/README.md). The repository's default `tools/current_runtime/source` is an earlier runtime and is not this 3935-function basis.

The manifest is 8900 bytes, SHA-256 `513cc4d321c352710b43d12a30e4c6b0b39868fea934db7a4302679850961d86`. The aggregate runtime is 12938614 bytes, SHA-256 `60b7dfe2d6912605bc64a903cdcb71511c491f06c868869d29b1cafe329012a2`. Every restored unit must match the independent parent contract and manifest exactly.

The entry validates its own source, parent contract and complete encoded, compressed and decoded carrier before creating output. It refuses changed resources, duplicate or unsafe paths, symlink components, hard-linked inputs and an existing output. After restoring all 42 files, it verifies complete bytes, the nine recorded physical identity fields and exact tree membership again. An existing directory is never reused or replaced.

## Scope

Restoration is a source operation. It uses no network, Torch, compiler or previously built native objects. The compiler and linker remain explicit inputs to the source-to-native entries, which perform their own full validation and fresh compilation. This snapshot does not transfer any numerical qualification or mark a full PyTorch subsystem complete.
