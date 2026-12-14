# Combined1877 operator gates

These adapters rerun the frozen ReLU and Half-arithmetic suites on one explicitly
identified combined1877 image. They do not inherit either standalone image's
successful results or change either standalone build reader.

The combined profile SHA-256 is
`31b4678097a2be2c47095c3ad481022ac37e91486017203c9011dd7517538152`.
It names 1,877 functions in 34 objects, source
`ef404b2fec21c5651c2dbdd9becf13a12781752759503385811e7c8912efb38b`
and native ELF
`b0a77fd61837e66d1d20a2dfcdb9aaed347256801c3dc10193b3bde2f76cd239`.
The production reader is itself bound by its complete SHA-256. Its new linker
and builder explicitly use a 32 MiB linker-input budget; every original
source/object/process/stream/stack predicate is retained.

The only routed dependency is each original suite's `check_build.py` module.
The suites' native entry points are loaded through that same route during
physical replay. All original suite files are SHA-256 pinned, including
numerical comparisons, eleven-field literal Torch snapshots, source-lifetime
checks, rollback controls and Owner decoding. Each execution records the full
adapter, production reader and original suite source bytes alongside the
unchanged inner execution tree. Replay checks that complete source inventory.

## Fixed routes and scope

| Adapter | Original suite | Opcodes | Actions |
| --- | --- | --- | --- |
| `relu.py` | `tests/rankn_relu_v1` | 186–189 | ReLU (1) for F32/F64/F16/BF16 |
| `half.py` | `tests/rankn_half_arithmetic_v1` | 183–184 | add/sub/mul/true_divide (1–4) for F16/BF16 |

All scope limits of the original suites remain in force: CPU, ranks 0–64,
same-dtype inputs, no autograd and no promotion. These finite gates do not
close full PyTorch contracts or qualify inherited operations automatically.

## Reference collection

The commands below assume the repository is the working directory. Set
`HIA_ORACLE_PREFIX` to the completely verified private Python/Torch prefix,
`HIA_COPY_MANIFEST` to its entire original copy manifest, `HIA_RUN_ROOT` to an
existing directory for new results and `HIA_BUILD_ROOT` to the selected
combined cold-build directory containing `native/build.json` and
`native/heptatorch`. Every result directory must be new.

Run both reference collectors sequentially because they hold the same exclusive
private-prefix lock. The Half collector requires an explicit prefix argument.
After Half collection, its pinning command creates the exact five-file
reference manifest in the Half suite directory and runs its complete reader.
Do this in the same checkout as the native and replay gates; the Half reference
also binds the actual producer file identities.

The frozen Half reference contract is the fresh-private v2 version. Its five
files include the full copy manifest and complete before/after installation
inventories. It derives the support and total file counts from those actual
inventories while retaining the fixed 12,567-member official wheel gate. The
adapter pins this version's complete producer and reader source bytes.

```sh
"${HIA_ORACLE_PREFIX}/bin/python3.12" -I -B tests/rankn_relu_v1/reference.py \
  --wheel "${HIA_ORACLE_PREFIX}/pytorch-reference-wheel.whl" \
  --lock "${HIA_ORACLE_PREFIX}/strict-oracle.lock" \
  --copied-manifest "${HIA_COPY_MANIFEST}" \
  --output "${HIA_RUN_ROOT}/reference-relu"

"${HIA_ORACLE_PREFIX}/bin/python3.12" -I -B tests/rankn_half_arithmetic_v1/reference.py \
  --prefix "${HIA_ORACLE_PREFIX}" \
  --wheel "${HIA_ORACLE_PREFIX}/pytorch-reference-wheel.whl" \
  --lock "${HIA_ORACLE_PREFIX}/strict-oracle.lock" \
  --copied-manifest "${HIA_COPY_MANIFEST}" \
  --output "${HIA_RUN_ROOT}/reference-half"

python3 -I -S -B tests/rankn_half_arithmetic_v1/pin_reference.py \
  --reference "${HIA_RUN_ROOT}/reference-half"
```

## Native matrix, controls and replay

The two native commands have the same arguments. Omit `--limit` to require
the full fixed population; any selected limit produces an explicit smoke
result. Half controls require actual Torch observations. ReLU controls use
their unchanged independent integer expectations and do not accept a reference
argument.

```sh
python3 -I -S -B tests/rankn_combined_v1/relu.py native \
  --binary "${HIA_BUILD_ROOT}/native/heptatorch" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --reference "${HIA_RUN_ROOT}/reference-relu" \
  --output "${HIA_RUN_ROOT}/combined-relu-matrix"

python3 -I -S -B tests/rankn_combined_v1/half.py native \
  --binary "${HIA_BUILD_ROOT}/native/heptatorch" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --reference "${HIA_RUN_ROOT}/reference-half" \
  --output "${HIA_RUN_ROOT}/combined-half-matrix"

python3 -I -S -B tests/rankn_combined_v1/relu.py controls \
  --binary "${HIA_BUILD_ROOT}/native/heptatorch" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --output "${HIA_RUN_ROOT}/combined-relu-controls"

python3 -I -S -B tests/rankn_combined_v1/half.py controls \
  --binary "${HIA_BUILD_ROOT}/native/heptatorch" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --reference "${HIA_RUN_ROOT}/reference-half" \
  --output "${HIA_RUN_ROOT}/combined-half-controls"

python3 -I -S -B tests/rankn_combined_v1/relu.py replay \
  --execution "${HIA_RUN_ROOT}/combined-relu-matrix" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --reference "${HIA_RUN_ROOT}/reference-relu" \
  --output "${HIA_RUN_ROOT}/combined-relu-matrix-replay.json"

python3 -I -S -B tests/rankn_combined_v1/half.py replay \
  --execution "${HIA_RUN_ROOT}/combined-half-matrix" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --reference "${HIA_RUN_ROOT}/reference-half" \
  --output "${HIA_RUN_ROOT}/combined-half-matrix-replay.json"

python3 -I -S -B tests/rankn_combined_v1/relu.py replay \
  --execution "${HIA_RUN_ROOT}/combined-relu-controls" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --output "${HIA_RUN_ROOT}/combined-relu-controls-replay.json"

python3 -I -S -B tests/rankn_combined_v1/half.py replay \
  --execution "${HIA_RUN_ROOT}/combined-half-controls" \
  --build-report "${HIA_BUILD_ROOT}/native/build.json" \
  --reference "${HIA_RUN_ROOT}/reference-half" \
  --output "${HIA_RUN_ROOT}/combined-half-controls-replay.json"
```

The original cold-pair reader is exposed as one additional command:

```sh
python3 -I -S -B tests/rankn_combined_v1/relu.py cold-pair \
  --first /absolute/combined-cold1/native/build.json \
  --second /absolute/combined-cold2/native/build.json \
  --output "${HIA_RUN_ROOT}/combined-cold-pair.json"
```

## Retained local results

The new combined reader and both standalone readers accepted their own
complete images and rejected each other in the corresponding ReLU and Half
cross-image controls. The ReLU controls were then run
on the actual combined1877 ELF and passed: 120 refusal transactions, 20
retained-view calls, four real 24 MiB allocation failures and four successful
smaller allocations in the same native children. Physical replay consumed all
324 frames and 348 Owner observations across eight children. Compact reports
are in `reports/`; their full raw execution is retained separately.

The strict actual Torch matrix and the Half controls remain separate gates.
No result for them is claimed by the local ReLU control run.
