# Original F64 four-case gate on common2757

This package executes the entire original
tests/common2699_f64_factory_successor_v1/run.py with the same cases, engine,
reference reader, physical transport, Owner model and numerical assertions used
by the common2712 successor. Its six reversible adapter sites change only the
binding import, required source/build paths, description and report identity.

The new executable must first pass
tests/common_frontier2757_v1/binding.py: all fixed component sources, complete
2757 recomposition, original complete compiler/linker artifact admission and
every native object. The F64 binding does not inherit numerical qualification
from common2712, typed2748 or gcd2719.

The original common2712 model-source contract runs on the complete fixed
2712 F64 component and its exact2699 ancestor. Of its twenty selected model
functions, nineteen complete bodies remain identical in common2757. The
declared exception is tensor_row_release: its complete body must equal the
fixed typed2748 wrapper, and the entire original body must recover byte for
byte from typedclone2711_previous_tensor_row_release. The full original
f64seedversion_original_seed alias is also required. The Python Owner model,
every descriptor word, all eight live tables, numerical values, versions,
private gradient ownership and lifetime assertions remain unchanged.

## Run

Use one checkout for the original reference collector and these gates.
The original reference reader verifies the real collector's absolute argv,
all original source bytes, loaded Torch members, both process EOFs and the
entire gzip stream.

First collect the original complete four-case reference with the pinned
Torch interpreter:

    python3.12 -I -S -B tests/common2699_f64_factory_successor_v1/collect_reference.py \
      --python /absolute/pinned-torch/bin/python \
      --output /absolute/evidence/f64-reference

Create an ordinary temporary directory and keep it on the same filesystem
as the native and replay output directories. Each output must be new.

    python3.12 -I -S -B tests/common2757_f64_factory_successor_v1/run.py \
      --mode native \
      --binary /absolute/common2757/native/heptatorch \
      --build-report /absolute/common2757/native/build.json \
      --ancestor-source /absolute/common2699/aggregate.hepta \
      --reference /absolute/evidence/f64-reference \
      --output /absolute/evidence/f64-native \
      --temporary-root /absolute/evidence/temporary

    python3.12 -I -S -B tests/common2757_f64_factory_successor_v1/run.py \
      --mode replay \
      --binary /absolute/common2757/native/heptatorch \
      --build-report /absolute/common2757/native/build.json \
      --ancestor-source /absolute/common2699/aggregate.hepta \
      --reference /absolute/evidence/f64-reference \
      --evidence /absolute/evidence/f64-native \
      --output /absolute/evidence/f64-replay \
      --temporary-root /absolute/evidence/temporary

Successful report.json files have statuses
PASS_ALL4_EXPLICIT_F64_FACTORY_SUCCESSOR_CASES and
PASS_ALL4_AND_EVERY_PHYSICAL_OWNER_REPLAYED respectively. Both require four
cases and sessions, twelve backward calls, eight leaf retain no-ops,
twenty-six successful-prefix rollbacks and twenty-six stale-capability
refusals. Replay reconstructs and compares every original result and
complete physical transport record to the actual native evidence.

The preserved legacy and legacy-replay modes retain the historical status5
refusal assertions. Their actual failures are not reclassified as numerical
success. Native legacy mode deliberately returns exit status 1 after its
complete retained-failure report.

Source checks, help output and reference collection alone do not qualify
common2757. Only a completed native run and its complete replay on the
admitted common2757 ELF provide the stated four-case result. This scope
does not claim complete F64 autograd, historical original35, Generator131
or a full PyTorch rewrite.
