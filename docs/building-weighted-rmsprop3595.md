# Build the corrected weighted-loss and RMSprop HIA runtime

The `weighted-rmsprop-saved3595` entries reconstruct the complete HIA source for
weighted class-index losses and owned F32/F64 RMSprop. They call the existing
source producers, native builders and resource gates with their original checks.

## Reconstruct the source

From a checkout with fresh output directories:

```sh
make -j4 weighted-rmsprop-saved3595-source
```

The result is `build/weighted-rmsprop-saved3595-source/aggregate.hepta`: 3,595
functions, 11,610,531 bytes, SHA256
`44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`.
Its adjacent `source-admission.json` contains the complete source checks.

Make first reconstructs the FMA, double, triple, AMSGrad, corrected Adam and
joint3471 chain in the [F32 guide](building-f32-chains.md). Joint3471 feeds the
original weighted loss producer, its Saved geometry correction, and RMSprop.
The RMSprop branch retains math3487, public3532 and scalar-default3542 before
adding F64 parameters and the corrected F64 square-root route. The previous
combined3595 source is reconstructed for the complete source inverse. The final
producer combines corrected weighted3483 with RMSprop3583 and checks all three
parent inverses and the complete previous3595 inverse.

Every producer runs once in a single Make invocation, including requests for
several targets under `-j`. Every producer requires its output directory to be
absent. For another run, choose fresh directories for all producers being
executed or use a fresh checkout/build root.

| Target | Default source output | Make override |
| --- | --- | --- |
| `class-index-weighted3483-source` | `build/class-index-weighted3483-source` | `CLASS_INDEX_WEIGHTED3483_SOURCE_OUTPUT` |
| `class-index-weighted-saved3483-source` | `build/class-index-weighted-saved3483-source` | `CLASS_INDEX_WEIGHTED_SAVED3483_SOURCE_OUTPUT` |
| `owned-rmsprop-f643582-source` | `build/owned-rmsprop-f643582-source` | `OWNED_RMSPROP_F643582_SOURCE_OUTPUT` |
| `owned-rmsprop-f64-sqrt3583-source` | `build/owned-rmsprop-f64-sqrt3583-source` | `OWNED_RMSPROP_F64_SQRT3583_SOURCE_OUTPUT` |
| `weighted-rmsprop3595-basis-source` | `build/weighted-rmsprop3595-basis-source` | `WEIGHTED_RMSPROP3595_BASIS_SOURCE_OUTPUT` |
| `weighted-rmsprop-saved3595-source` | `build/weighted-rmsprop-saved3595-source` | `WEIGHTED_RMSPROP_SAVED3595_SOURCE_OUTPUT` |

The `basis` target supplies the whole-source inverse. The corrected Saved target
is the current combined candidate. Its weight path uses `save_public` and
`saved_logical`, retaining the original geometry and normal lifetime behavior.
Exactly two weight functions differ from the previous combined source; all
3,593 other function bodies remain identical.

## Run the resource-observed paired native build

```sh
make -j4 weighted-rmsprop-saved3595-runtime \
  UNIFIED_COMPILER=/absolute/path/to/stack-module-compiler \
  UNIFIED_LINKER=/absolute/path/to/stack-linker-session
```

The complete tool identities are fixed:

| Tool | Bytes | SHA256 |
| --- | ---: | --- |
| Compiler | 729,088 | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Linker | 450,560 | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |

`WEIGHTED_RMSPROP_SAVED3595_BUILDER` defaults to the frozen eight-file builder
used by joint3471. Its full population is in
[native-builder-lock.json](../tools/current_runtime/weighted_rmsprop3595_saved_geometry_v2/native-builder-lock.json).
The original supervisor remains
`tools/current_runtime/unified_profiles_r126_v1/process.py`.

`WEIGHTED_RMSPROP_SAVED3595_OUTPUT` defaults to
`build/weighted-rmsprop-saved3595-native`. The original driver resolves every path
before changing child working directories, including overrides containing spaces.
Native outputs are `build/native-first/heptatorch` and
`build/native-second/heptatorch` beneath that output directory. The wrapper also
preserves the complete sampled resource report, paired-build report and process
streams.

The unchanged resource profile requires 8 GiB startup disk space, a 2 GiB disk
reserve, 3 GiB startup available memory and a 2 GiB memory reserve. It retains
the 4 GiB output cap, 3.5 GiB early-stop threshold, two-second sampling interval
and 3,600-second execution budget. The same source, compiler, linker, 31-unit
partition, complete product comparisons, modes and process cleanup checks remain
required. A host that cannot meet a budget fails the existing resource gate.

The completed [independent paired build](../tools/current_runtime/weighted_rmsprop3595_saved_geometry_v2/evidence/actual-H-paired-v2)
produced identical 13,115,392-byte native images with SHA256
`877b59840454996307adf1cce9fcbdb04907398e8de589ecf6d633ab0f56c6c7`.
All 100 product identities and modes and all 49 resource observations passed.

## Replay the complete saved public matrices

```sh
make weighted-rmsprop-saved3595-public63-replay
make weighted-ce-rmsprop-saved3595-public48-replay
```

These Python standard-library commands recover saved observations and run their
original comparisons. They compile no backend, execute no native image and
import no Torch.

The [public63 package](../reports/weighted_rmsprop_saved_geometry3595_public63_v1/README.md)
covers 63 cases, 314 cycles, 3,660 snapshots, 40,260 metadata fields, 5,908 exact
F32 words, 5,390 exact F64 words and 16,119 public frames, with zero differences.
The [public48 package](../reports/weighted_ce_rmsprop_saved_geometry48_v1/complete-observations-v1/README.md)
recovers all 448 original files and invokes its unchanged comparator over 48
weighted-CE/RMSprop cases: 384 cycles, 3,936 snapshots, 47,232 public fields and
16,656 frames, with zero differences under the original numerical policy.
That policy retains the original F32 tolerance, exact signed-zero behavior,
and exact metadata, I64 and scalar F64 checks.

The output overrides are `WEIGHTED_RMSPROP_SAVED3595_PUBLIC63_REPLAY_OUTPUT` and
`WEIGHTED_CE_RMSPROP_SAVED3595_PUBLIC48_REPLAY_OUTPUT`. Their defaults are
`build/weighted-rmsprop-saved3595-public63-replay` and
`build/weighted-ce-rmsprop-saved3595-public48-replay`. Select fresh directories.

## Actual entry verification and acceptance scope

The [entry regression](../tests/weighted_rmsprop_saved3595_checkout_v1/evidence/actual-v1/report.json)
actually executes all nine complete producers downstream of a supplied frozen
joint3471 source. It requests those targets together under parallel Make, with
paths containing spaces, and reproduces the complete expected3595 source. Each
producer runs its own original checks, and every source input remains unchanged
during that execution.

The same regression dry-runs the full ordinary dependency graph: fifteen source
producers followed by the original resource-observed native driver, each once.
It also checks both saved-replay command lines. This entry regression does not
rerun the supplied joint3471 producer, native compilation or saved numerical
comparisons; their separately executed complete records are linked above.

The public63 and public48 results qualify their declared public numerical
matrices on this exact image. CE203+12, the original fourteen-field lifetime
matrix, other device/dtype domains and complete upstream/subsystem acceptance
retain separate gates. The [full acceptance ledger](../compatibility/full-acceptance.json)
remains **HOLD**.
