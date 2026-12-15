# Layout operations and typed backward in one native program

This composer adds the fixed expand225 and repeat226 implementation to a
complete IEEE automatic-backward parent. It retains every parent function body
except the command router. Eighteen layout helper bodies remain byte-identical;
the nineteenth retains the complete parent dispatcher.

The common 2019 source and complete 2038 layout source are checked by their
whole SHA-256. Added symbols must be disjoint, every source byte must parse,
external runtime bindings must remain identical, and removing the added
functions must recover the complete parent byte for byte.

## Reproduce the tested 2090 image

First build [the complete 2071 runtime](../autograd_v1/README.md). Use its
complete source2019 and native/runtime.hepta as the inputs below. All output
directories must be new.

```sh
python3 -I -S -B tools/current_runtime/rankn_expand_v1/compose.py \
  --parent /build/autograd/stages/source2019/aggregate.hepta \
  --output /build/layout/expand2030
python3 -I -S -B tools/current_runtime/rankn_repeat_v1/compose.py \
  --parent /build/layout/expand2030/aggregate.hepta \
  --output /build/layout/layout2038
python3 -I -S -B tools/current_runtime/layout_autograd_v1/compose.py \
  --parent /build/autograd/native/runtime.hepta \
  --common-parent /build/autograd/stages/source2019/aggregate.hepta \
  --layout-source /build/layout/layout2038/aggregate.hepta \
  --output /build/layout/composed
python3 -I -S -B tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py \
  --runtime /build/layout/composed/aggregate.hepta \
  --rng tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta \
  --owners tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta \
  --name layout-autograd2090-v1 --prefix hialayout_ad \
  --output /build/layout/source
python3 -I -S -B tools/current_runtime/linker_input32_v1/portable.py \
  --manifest /build/layout/source/manifest.json --source-root /build/layout/source \
  --compiler /tools/stack-module-compiler --linker /tools/generator-session-linker32 \
  --output /build/layout/native
```

The executed local composition produced 2,090 functions and 38 native units.
The source SHA-256 is
29fc001d4cfc7147aa795a51aef6c521ea3fc2d6533448b9108cd847bffb4030;
the 8,003,584-byte executable SHA-256 is
36a6c298dc25b706c38c2526ed626d6d7b5957ec40e6aa838f732b9045edc0f3.

## Validation

The [local receipt](../../../reports/layout_autograd_v1/local-validation.json)
records actual native execution on that same executable: 138 expand cases,
2,004 repeat/tile cases, 36 alias/copy integration cases, 12 branching cases,
real allocation/refusal controls and six interleaved layout/autograd scenarios.

The [interleaving test](../../../tests/layout_autograd_v1/README.md) inserts
successful and failing layout transactions while shared-leaf graphs and
published gradients remain live. Its original independent graph reader checks
all public values, gradient bindings and all eight Owner tables after each
insertion.

These local numerical expectations are independent mathematical calculations.
The GitHub workflow runs the separately pinned actual Torch reference.
Automatic gradients through expand/repeat, general DAG autograd, and all
PyTorch contracts are still outside this composition's qualification. Inputs
accepted by the source composer require fresh execution checks; composition
alone does not qualify arbitrary parent changes. The default runtime is not
changed here.
