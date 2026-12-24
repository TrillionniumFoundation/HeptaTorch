# Ordinary F32 activation source and cold-build gate

This gate reconstructs the complete published Hardtanh, ReLU6, LeakyReLU and Threshold HIA implementation and verifies an independently rebuilt native image. Its source package is pinned to commit `83210a91c51af230d48c132e288ec4732e302da9` and every one of the 45 published files is listed in `LOCK.json`.

## What the gate checks

The portable package restores 479 files. The gate verifies the complete current 82-file source tree and 14-file client, runs the original inverse script, and checks all 82 source files and 14 client files for each of the three original parents. It then uses the bundled compiler and linker to run all 64 compilations and the link from fresh inputs.

The complete compiler inputs, ELF outputs, all 23,821 external relocations, link request, process exit codes and complete output streams are checked. The final 16,670,720-byte image must have SHA-256 `cb9afb18bc92efe594bcf6ebf4d49bfbeadf4ab9b68cb5e98b30356b35aabd37`. All 14 existing limits remain fixed.

## Run locally

Use Linux x86-64 with Python 3 and a fresh output directory:

```sh
python3 -I -S -B tools/ci/ordinary_f32_api_rebuild_r46_v1/run.py \
  --repository . \
  --output /tmp/heptatorch-ordinary-f32-api-cold-check \
  --lock-sha256 bc392196321410e3fc20ca13fea201119cb5e031572b1f314bae0f5b9961db08
```

The runner downloads nothing and does not execute the rebuilt runtime. A successful result means complete source restoration, three parent inverses and exact cold-image reproduction. The separately recorded 252-case and 324-case API qualifications and original 42-case message qualification remain separate evidence. This gate does not promote the default runtime or assert completion of the full PyTorch rewrite.

The workflow runs on changes to its source package or gate and supports manual dispatch. Full reconstruction records, compiler and linker outputs, and failures are retained as an artifact. `VALIDATION.json` records the actual local execution of this exact gate; hosted Actions status must be assessed from the associated run.
