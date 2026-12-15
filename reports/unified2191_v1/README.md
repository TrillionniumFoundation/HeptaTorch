# Unified native autograd and layouts

The source entry point at `tools/current_runtime/unified_autograd_v1/build.py` reconstructs both typed autograd families, integrates their transactional session dispatch, and adds expand, repeat/tile and unfold to one native HIA program. The current source contains 2,191 functions and compiles into 40 fresh objects plus one native link.

The local complete build reconstructed the 2,019-function parent and the unchanged 2,077-function Add/view-chain branch from their source constructors. Its historical transpose input was supplied as the exact 5,143,093-byte source from commit `89917308c0df1b0de215e500de9d4cfbadfd5d58`, with SHA-256 `50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102`. It reused the pinned native compiler and linker; all application objects were compiled anew.

The complete final source has SHA-256 `8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf`. The 8,347,648-byte native executable has SHA-256 `921fb218c9dd28708f8a69d08c3923a009a7fce0188e426194ca8f539e3d819c`.

## Reproduce the build

```sh
python3 -I -S -B tools/current_runtime/unified_autograd_v1/build.py \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/generator-session-linker32 \
  --output /absolute/new/unified-native
```

The default entry point fetches only the pinned historical1572 source through an isolated Git store. `--original1572 /absolute/source.hepta` supplies that exact source directly. `--source2019` and `--source2077` accept only their complete fixed source identities and explicitly record that source construction was skipped for the supplied stage. They do not reuse native objects. `--ca-bundle` selects a trusted CA bundle for the historical Git fetch.

The build retains process streams and records every stage's complete identity. Its scope is source reconstruction and native compilation. Numerical qualification is performed by the separate tests on that exact executable.

## Fresh unfold comparison

The integrated executable passed all 1,800 frozen unfold recipes against a newly executed official PyTorch 2.15.0+cpu reference: 1,242 successful operations and 558 upstream argument refusals. Every recipe was within the compared representation; five separate representation-limit controls remained explicit. Additional controls covered 20 AD refusals, 13 header/handle refusals, two late-error rollbacks and the exact empty-dimension boundary.

The run checked 12,357 native frames, 11,035 complete Owner observations and 1,840 rollback frames. The reference checked all 12,567 immutable installed wheel members before and after execution. `build-and-unfold.json` pins the source, executable, underlying reports and exact result populations.

## Current integration blocker

The first actual Torch repeat comparison exposed a genuine difference for an empty vector and repeat factor `-9223372036854775808`: Torch requires a rejected operation, while this executable returned success. The independent mathematical population had not exposed this upstream edge behavior. The original test and actual reference expectations are preserved; a native correction is being prepared.

The whole integrated gate is therefore still open. The 284-case finite backward regression and remaining finite layout comparisons are separate executions, and no complete-PyTorch rewrite claim follows from the source count or this unfold result.
