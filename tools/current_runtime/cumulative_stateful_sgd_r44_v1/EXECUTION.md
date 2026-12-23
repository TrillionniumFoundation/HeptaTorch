# Reproduction commands

Replace each uppercase path with an absolute path. Every output directory must be absent. The training diagnostic currently exits 1 with four preserved F64 failures.

## Cold source/native reproduction

```sh
python3 -I -B -S tools/current_runtime/cumulative_stateful_sgd_r44_v1/build.py --repository REPOSITORY --compiler COMPILER --linker LINKER --output FRESH_COLD --inputs-sha256 3b1a0281bba88a56499f09099a0257f4a577c36bcc6b3c6495803f26e400c0c5
```

## Seven new SGD gates and original family

```sh
python3 -I -B -S tools/current_runtime/cumulative_stateful_sgd_r44_v1/tests/sgd/run.py --native FRESH_COLD/native/heptatorch --client14 FRESH_COLD/source/client14 --torch-python TORCH_VENV/bin/python --repository REPOSITORY --output FRESH_SGD --inputs-sha256 e6dfed4f5f42ec4de058aed6d2b4f3d67e4942c70fca9bd6a59c1d932ee97c70
```

## Complete eight-case actual-training diagnostic

```sh
python3 -I -B -S tools/current_runtime/cumulative_stateful_sgd_r44_v1/tests/training/run.py --native FRESH_COLD/native/heptatorch --client14 FRESH_COLD/source/client14 --torch-python TORCH_VENV/bin/python --torch-source TORCH_VENV/lib/python3.12/site-packages/torch/optim/sgd.py --output FRESH_TRAINING --inputs-sha256 8e536aeb6ca11dcba96bc93d0d9365e9a7aaac14d064b24756d6d59b1543fc76
```

The compiler/linker pins are fixed in EXPECTED.json. The actual Torch SGD source is 20,307 bytes / a187e9eded4e5b6ac269b8000fe18688b84a8bad53be9daa670f73ab5456fd08. Keep the virtual-environment interpreter spelling; do not resolve it outside the venv or add -S to its Torch worker.
