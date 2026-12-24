# Ordinary F32 Softplus and Mish source and cold-build gate

This gate reconstructs the complete HIA source package published at commit `5df946b331b1ec6a968c7f5e483b43af4d669781`. All 35 namespace members are locked by their complete bytes, SHA-256, and Git executable mode.

## Verification

The package restores all 198 payload files plus its inventory. The gate checks the exact 82-file current source and 14-file active client, then executes all three original inverses and verifies all 82 source files and 14 clients for the Mish mother, independent Softplus donor, and common ordinary F32 API parent.

All 64 source units are compiled from fresh inputs with the bundled, pinned compiler and linker. The gate checks all 65 original product hashes, complete compiler inputs and output streams, the 23,885 ELF relocations, the complete link request, and the final 16,756,736-byte image with SHA-256 `7f8c2cf8d2c71582471d124bb752ff422567130c44a1eb5a37e6b8cc6acbe986`. All 14 original limits remain fixed.

## Run

Use Python 3 on Linux x86-64 and a new output directory:

```sh
python3 -I -S -B tools/ci/ordinary_f32_softplus_mish_rebuild_r46_v1/run.py \
  --repository . \
  --output /tmp/heptatorch-ordinary-f32-softplus-mish-cold \
  --lock-sha256 498164f7a6cbdf852379a8bcf2ccccccd3ba378b0f55f49c58480ed6e733dff6
```

The runner downloads nothing. Its result covers complete source restoration, three full parent inverses, and exact cold reproduction. The rebuilt tensor runtime is not executed here. The separately recorded same-image behavioral qualifications retain their own controls, references, ownership checks, and complete wire replays.

The workflow runs on changes to this source package or gate and supports manual dispatch. Full process records, outputs, failures, restored sources, and cold products are retained as an artifact. `VALIDATION.json` records execution of the exact gate in a fresh local checkout. Hosted Actions status is recorded only after its real run completes.

This gate leaves the default runtime and full PyTorch acceptance status unchanged.
