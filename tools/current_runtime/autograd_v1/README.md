# Build the HIA typed-backward runtime

This entry point reconstructs and cold-builds the complete 2,071-function
runtime with the corrected typed-view release path. It combines the retained
2019 VJP routes with typed leaf backward, multilevel view backward and IEEE
Half/BFloat16 seeds and gradient accumulation.

From the repository root, provide the pinned native compiler and linker and a
new output directory:

    python3 -I -S -B tools/current_runtime/autograd_v1/build.py \
      --compiler /absolute/path/to/stack-module-compiler \
      --linker /absolute/path/to/generator-session-linker32 \
      --output /new/autograd-build

By default the command runs the existing source2019 constructor pipeline.
For repeated development builds, an existing complete 2019 source can be
provided. Its entire SHA-256 must match the fixed source:

    python3 -I -S -B tools/current_runtime/autograd_v1/build.py \
      --source2019 /existing/source2019/aggregate.hepta \
      --compiler /absolute/path/to/stack-module-compiler \
      --linker /absolute/path/to/generator-session-linker32 \
      --output /new/autograd-development-build

The optional source skips only construction of that exact 2019 input. Every
subsequent source stage, all 38 native units and the final link are run anew.

## Source stages and outputs

The build verifies the complete source identity at each stage:

| Stage | Functions | Role |
| --- | ---: | --- |
| source2019 | 2,019 | Complete retained typed-view VJP runtime |
| common1988 | 1,988 | Exact common source recovered from the retained command alias |
| leaf2012 | 2,012 | Typed leaf backward composed with the common source |
| combined2043 | 2,043 | Leaf backward combined with all retained 2019 VJP routes |
| chain2069 | 2,069 | Multilevel typed-view backward with corrected release validation |
| ieee2071 | 2,071 | IEEE seeds and accumulation through the existing Half/BFloat16 arithmetic |

The final executable is native/heptatorch. Its complete source is
native/runtime.hepta; source admissions are retained under stages/.
The top-level report.json records source identities, tool identities, actual
subprocess exits, elapsed times and the final executable identity.
processes/ contains every stage's complete stdout and stderr.
native/build.json retains all 38 object builds, the native linker result and
the stack-budget inspection.

The compiler and linker are the same pinned native tools documented by
[the source2019 build](../source2019_v1/README.md). This command consumes those
tools; it does not bootstrap them. Failed stages preserve available outputs
and process streams. Retry with a fresh output directory.

## Build result

PASS_NATIVE_BUILD_ONLY confirms reconstruction of the pinned source and a
fresh native application build. Numerical and lifecycle qualification use
separate native tests.

This route records its own complete source and build results. It does not run
the historical predecessor-image cold-build gates required by the older
ancestry readers, transfer their qualification, execute PyTorch reference
cases, or promote the runtime. Both runtime_qualified and
full_pytorch_rewrite_complete remain false in the build report.

