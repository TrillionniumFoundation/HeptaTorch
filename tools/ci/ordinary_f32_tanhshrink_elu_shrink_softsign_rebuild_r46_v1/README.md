# Tanhshrink / ELU / Shrink / Softsign: exact source-only cold CI

This gate locks the complete frozen `tools/current_runtime/ordinary_f32_api_tanhshrink_elu_shrink_softsign_r46_v1` namespace: 54 files, 24,272,076 bytes, all Git blob identities and modes. Its lock is independent of a moving branch head and is pinned in the workflow by SHA-256 `eae089c8da4157c17c8075255da4b4782f6e5cf53a2a21581dc83e2e4286405a`.

The source bundle restores 1,300 files from 750 content-addressed blobs and 35 shards. The original verifier reconstructs all three complete parents (`base`, `mother`, `tanhshrink`), each with 82 source inputs and 14 client files, and verifies both query composition orders. All 4,352 functions, 64 units, original typed ABIs, owners, dependency constraints and 14 compiler limits remain bound.

The gate calls the unchanged restore, source-verification and rebuild entries in three separate processes. It records each exit code and complete stdout/stderr. The rebuild performs 64 fresh object compilations and one link with the bundled fixed compiler and linker. Every product must match the original bytes and SHA-256; the gate reconstructs the entire link request and counts all 23,904 relocations.

Expected native image: 16,728,064 bytes, SHA-256
`fa36c81b798f657f0e8b59fe7cd4177c31703ff28a4341cfa4689c2680d03234`.

Run after the matching frozen source namespace is present, with a fresh output path:

```bash
python3 -I -S -B tools/ci/ordinary_f32_tanhshrink_elu_shrink_softsign_rebuild_r46_v1/run.py --repository . --output ci-ordinary-tanhshrink-elu-shrink-softsign-cold --lock-sha256 eae089c8da4157c17c8075255da4b4782f6e5cf53a2a21581dc83e2e4286405a
```

Use Linux x86-64 and keep Python assertions enabled. No external package installation or prebuilt object reuse is required. The workflow retains complete logs and build outputs on success or failure.

`VALIDATION.json` records the completed local source-only run. This gate executes the compiler and linker; it does not execute the resulting tensor runtime, rerun Torch, add behavioral qualification cases, promote the default runtime, or establish complete PyTorch compatibility. Stored 3,050-case qualification evidence in the source package remains evidence of its original executions.
