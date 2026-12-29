# R53 optimizer clients for the R51 HIA runtime

The canonical client now exposes `Adam` and `AdamW` using the existing native
F32 optimizer service. Both clients include the R52 SGD closure/reference repair
and the R53 Adam gradient-lifetime repair. Optimizer values, moment state and
parameter updates are computed by the HIA executable.

The assembler checks every original R51 source/client byte before changing
exactly the two `optim.py` files. All 82 native-source files and the other 26
client files remain identical. Canonical SGD retains its complete R52 class
body; canonical and matching Adam/AdamW have identical class bodies.

## Reproduce

Use Python 3.12 or newer and fresh output directories:

```sh
make r51-native HT_R51_OUTPUT=/tmp/heptatorch-r51-native
make r53-optimizer-source \
  HT_R53_OPTIM_BASE=/tmp/heptatorch-r51-native/candidate \
  HT_R53_OPTIM_OUTPUT=/tmp/heptatorch-r53-optimizer
make r53-optimizer-test \
  HT_R53_OPTIM_OUTPUT=/tmp/heptatorch-r53-optimizer \
  HT_R53_OPTIM_BINARY=/tmp/heptatorch-r51-native/native/heptatorch \
  HT_R53_OPTIM_TEST_OUTPUT=/tmp/heptatorch-r53-optimizer-tests
```

Direct assembly is also available:

```sh
python3 -I -S -B tools/current_runtime/canonical_adam_r53_v1/apply.py \
  --base-assembly /tmp/heptatorch-r51-native/candidate \
  --output /tmp/heptatorch-r53-optimizer
```

Select `canonical-client14` or `client14` below that output as the Python import
root and pair it with the R51 image. The image SHA-256 is
`05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310`.

## Continuous integration

The [R53 native workflow](../../../.github/workflows/canonical-adam-r53-native.yml)
restores all 110 pinned files, cold-builds the native image, assembles both clients
and executes the complete six-run, 184-case optimizer controller. Relevant source
and test changes trigger it; a manual workflow dispatch is also available. It
preserves compiler/linker records and every native request/response trace even
when a step fails.

The same three Python commands were executed in a fresh replacement executor.
The controller passed all 184 cases and checked all 14,162 frame pairs. Its
[complete CLI reproduction records](../../../tests/python_canonical_adam_r53_v1/evidence/CLI_REPRODUCTION.json)
include the new cold build, original runner bytes, both clients and all native
frames. This local execution is recorded separately from GitHub Actions results.

## Actual execution

The independent R51 build completed all 64 compiler children and the linker in
129.048557 seconds. Its 16,723,968-byte image reproduced the published bytes.
The final clients passed the following separate populations on that image:

| Population | Canonical | Matching |
| --- | ---: | ---: |
| Adam/AdamW native lifetime, exact updates and state failures | 40/40 | 40/40 |
| `zero_grad` truthiness and exceptional conversion | 26/26 | 26/26 |
| Existing F32/F64 SGD lifecycle and closure regression | 26/26 | 26/26 |

All 184 final native processes closed cleanly. Complete readback checked 14,162
request/response pairs. The [integration records](../../../tests/python_canonical_adam_r53_v1/)
also preserve four earlier executions, their exact clients and all original
frames. The [Adam repair records](../adam_gradient_lifecycle_r53_v1/) retain the
original 14/40 result and every intervening failure.

This increment exposes CPU F32 rank-0..4 Adam/AdamW with scalar hyperparameters
and the existing nondifferentiable native optimizer path. Full dtype/device,
fused/foreach, differentiable-optimizer and whole-PyTorch contracts remain open.
