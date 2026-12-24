# Softplus/Mish shared F32 source and exact cold build

This gate checks all 58 files of the published c92 source namespace, including their complete bytes, Git blob hashes and modes. It restores all 665 payload members and executes the original source verifier and all four complete source82/client14 parent inverses. It then runs the original 64 HIA compiler processes and linker, verifies all 65 outputs, reconstructs the complete link request, and counts all 23,894 external relocations.

The qualified image is 16,723,968 bytes, SHA-256 `c92e25e5b4143e556b7742f6e76742cbee25561c423a68f2319dc227da4d36fa`. It contains 4,352 functions across 64 units. The fourteen original build limits remain fixed; no object is reused. The lock binds the 58-file source publication at commit `3d896cefb98bece5218c686d4706a8f955bbb142`.

Run on Linux x86-64 with Python 3. The source bundle contains the pinned compiler and linker. From the repository root, use a new output directory:

```sh
python3 -I -S -B tools/ci/softplus_mish_shared_f32_rebuild_r46_v1/run.py \
  --repository . \
  --output /tmp/heptatorch-softplus-mish-shared-f32-cold \
  --lock-sha256 9f2d6eb506debc34a8601760f6bf46897b15f2eb771796c4c7c33a70c12443c1
```

Full process output, build inputs, products, source inverses and stable nine-field filesystem identities are retained under the selected output directory. `VALIDATION.json` records the separate completed local source-only run; hosted CI records its own results when the workflow executes.

The separate 1,848-case behavioral qualification remains bound to its original actual execution. This gate rebuilds source and checks exact products; it does not execute tensor behavior, run PyTorch, or promote the default runtime. Full PyTorch acceptance remains open.
