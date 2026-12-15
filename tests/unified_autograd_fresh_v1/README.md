# Fresh Torch30 and native44 autograd regression

This successor regression executes the frozen2077 observer and its entire fixed
30-input population in a fresh, isolated CPython3.12 process using the locked
official Torch2.15.0+cpu wheel. It then executes all original44 native children
against a separately bound, freshly compiled native image. The original
qualification sources, historical fixture, numerical predicates and Owner
predicates remain byte-pinned.

The reference has 26 finite supported graph lifetimes and four independent
observations outside the candidate domain. The native population has those 26
lifetimes, four domain-refusal children and 14 refusal/rollback controls. A
candidate-domain refusal is not represented as a Torch rejection.

## Collect the complete actual reference

```sh
python3 -I -S -B tests/unified_autograd_fresh_v1/collect.py \
  --torch-python /absolute/path/to/reference/bin/python \
  --wheel /absolute/path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --output /tmp/fresh-torch30
```

The collector retains the actual child command, return code, stdout and stderr.
It never falls back to a model. The child validates the official wheel, every
immutable installed wheel member before and after execution, the Torch source
revision, actual AVX2 dispatch and the mapped `libtorch_cpu.so`. The environment
uses one CPU thread. The interpreter argument preserves its venv invocation
path.

The frozen observer records 30 lifetimes, 536 checkpoints, 1,874 snapshots,
31,858 snapshot fields and 82 actual backward calls for this population. All
fresh observed fields are compared with the historical actual observations.
Within each checkpoint, process-dependent numeric addresses are replaced by
their alias equivalence classes; no tensor metadata, values, Versions, graph
properties, release observations or alias relations are removed.

## Execute all native children

```sh
python3 -I -S -B tests/unified_autograd_fresh_v1/run.py \
  --binary /absolute/path/to/native/heptatorch \
  --expected-source-sha SOURCE_SHA256 \
  --expected-native-sha ELF_SHA256 \
  --reference /tmp/fresh-torch30 \
  --output /tmp/fresh-native44
```

The native directory must retain its complete cold-build inputs, unit objects,
compiler/linker streams, manifest and report. The original44 case predicates
consume the fresh Torch rows directly. All existing historical fixture checks
and new native build checks still run, and every admitted input is rechecked
after execution.

## Scope

This is a finite differential with verified official Torch bytes. Its reports
set `complete_private_reference_custody=false`: shared support libraries and a
venv do not meet the old collector's independently copied interpreter contract.
The old `collect.py` and its private-installation admission are not executed or
declared successful. The unmodified old observer's external-custody notice is
preserved. This package records the narrower custody scope explicitly and does
not claim the original2077 qualification, general autograd qualification or a
complete PyTorch rewrite.

The fresh reference is reusable for later native images. Each native result
binds the precise reference bytes and the actual new source/ELF identities.
