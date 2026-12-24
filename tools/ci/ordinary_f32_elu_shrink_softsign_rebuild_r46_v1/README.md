# ELU / Shrink / Softsign: exact source-only cold CI

This gate locks the complete frozen `tools/current_runtime/ordinary_f32_api_elu_shrink_softsign_r46_v1` namespace: 53 files, 24,084,032 bytes, all Git blob identities and modes. Its lock is independent of a moving branch head and is pinned in the workflow by SHA-256 `68c13392a2677ad8708f98d3c38cf2b8e94bb4594c0d3bc0f959950c6755b656`.

The source bundle restores 1,173 files from 604 content-addressed blobs and 35 shards. The original verifier reconstructs all four complete parents (`base`, `db21`, `shrink`, `softsign`), each with 82 source inputs and 14 client files, and verifies the full six-order query composition. All 4,352 functions, 64 units, original typed ABIs, owners, dependency constraints and 14 compiler limits remain bound.

The gate calls the unchanged restore, source-verification and rebuild entries in three separate processes. It records each exit code and complete stdout/stderr. The rebuild performs 64 fresh object compilations and one link with the bundled fixed compiler and linker. Every product must match the original bytes and SHA-256; the gate reconstructs the entire link request and counts all 23,904 relocations.

Expected native image: 16,723,968 bytes, SHA-256
`3cfc33536fe5a00d43ef412c0b8c3b0d8c5632db73344c41c77adef4068a8a27`.

Run after the matching frozen source namespace is present, with a fresh output path:

```bash
python3 -I -S -B tools/ci/ordinary_f32_elu_shrink_softsign_rebuild_r46_v1/run.py --repository . --output ci-ordinary-elu-shrink-softsign-cold --lock-sha256 68c13392a2677ad8708f98d3c38cf2b8e94bb4594c0d3bc0f959950c6755b656
```

Use Linux x86-64 and keep Python assertions enabled. No external package installation or prebuilt object reuse is required. The workflow retains complete logs and build outputs on success or failure.

`VALIDATION.json` records the completed local source-only run. This gate executes the compiler and linker; it does not execute the resulting tensor runtime, rerun Torch, add behavioral qualification cases, promote the default runtime, or establish complete PyTorch compatibility. Stored 2,850-case qualification evidence in the source package remains evidence of its original executions.
