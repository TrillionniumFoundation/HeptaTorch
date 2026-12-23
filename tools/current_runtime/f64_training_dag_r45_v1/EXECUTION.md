# Reproduction

Use a complete checkout containing the pinned parent namespaces. All output directories must be absent. The exact native toolchain is fixed in EXPECTED.json.

## Source and native image

```sh
python3 -I -B -S tools/current_runtime/f64_training_dag_r45_v1/build.py --repository REPOSITORY --compiler COMPILER --linker LINKER --output FRESH_COLD --inputs-sha256 4ffd6d00a40a7137aec03a04bff7614ea755a74cd701ac05647de6bb16b1d8fd
```

## training

```sh
python3 -I -B -S tools/current_runtime/f64_training_dag_r45_v1/tests/training/run.py --native FRESH_COLD/native/heptatorch --client14 FRESH_COLD/source/client14 --torch-python TORCH_VENV/bin/python --torch-source TORCH_VENV/lib/python3.12/site-packages/torch/optim/sgd.py --output FRESH_TRAINING --inputs-sha256 6894bd8ec05f54644824d7d8feab5bef3b19c76bc205f2dce3c1adc070a42159
```

## composition

```sh
python3 -I -B -S tools/current_runtime/f64_training_dag_r45_v1/tests/composition/run.py --native FRESH_COLD/native/heptatorch --client14 FRESH_COLD/source/client14 --torch-python TORCH_VENV/bin/python --torch-source TORCH_VENV/lib/python3.12/site-packages/torch/optim/sgd.py --output FRESH_COMPOSITION --inputs-sha256 4ba96d63f449725a5ac0fb9aff11f80ef28faf6ae34b067fc8f3c3d0ab522ed0
```

## graph16

```sh
python3 -I -B -S tools/current_runtime/f64_training_dag_r45_v1/diagnostics/graph16/run.py --native FRESH_COLD/native/heptatorch --client14 FRESH_COLD/source/client14 --torch-python TORCH_VENV/bin/python --torch-source TORCH_VENV/lib/python3.12/site-packages/torch/optim/sgd.py --output FRESH_GRAPH16 --inputs-sha256 2786f9dd861289fbf2c7d5f7e35849873d853665599f26b0c5e1fbecb1717bb9
```

The graph16 command is an open-contract diagnostic and must currently exit 1: five cases require the missing Tensor.add_ interface, and a retained-gradient side effect after a backward error differs. Its full actual outcomes are retained. The training and composition commands require all 8 and 52 cases respectively to pass.

Preserve the virtual-environment interpreter path. The actual-Torch worker runs without -S; the native worker uses -I -B -S and checks that Torch was not imported.
