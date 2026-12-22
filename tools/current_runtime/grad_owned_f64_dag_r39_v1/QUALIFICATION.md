# Saved ownership evidence and bounded companion

This directory keeps an opt-in ownership correction separate from the repository default frontend. The saved population contains **31 native sessions and 18 unique cases**: 13 constructor/retained-gradient controls with the historical frontend, the same 13 with the owned-reference companion, and five repeated-getter/backward controls with that companion.

The native candidate is 14,569,472 bytes with SHA256 `eec6deae9f18d28a2c404006ac23caa289e7265bc37af4f5b29035b783fb2410`. Its 34-unit source has 3,878 functions and 32,631 external calls. The two recorded cold builds each completed 35 compiler/linker processes. Their 34 objects, link request, image, and two tools form 38 byte-equal pairs. These are bounded build and ownership results; all 17 global gates remain **HOLD**.

## Verify the saved records

Use an absent output directory whose parent already exists:

```sh
python3 -I -S -B verify_saved.py --output /absolute/new/ownership-saved
```

The reader pins `READER_INPUTS.json` internally and checks every listed file. It decodes both strict base64 carrier parts, validates the complete compressed archive, and verifies all 219 archive members, including the original manifest. The archive preserves **218 original files / 634,516 bytes** from the controls directory, excluding the separately published frontend client.

Every saved request and response frame is checked with the unchanged frozen `probes/runner.py` protocol reader. The expected totals are **729 frames and 869 commands**. Case order and the complete fixed plans are checked, all non-transport semantic fields are compared exactly with the original frozen reports, and request/response bytes are checked against those frozen whole-stream hashes. The 18 owned-companion cases must reject every released handle with native status 1. The historical frontend controls deliberately leave one acquired gradient reference live, demonstrating why cache-hit balancing is needed.

The reader restores files only under the new output. Original paths and physical identity records remain historical data; newly restored files receive and record their own current identities. It checks all listed package inputs and restored files for unchanged complete bytes and nine current physical fields before returning success.

This saved-record operation executes no native image, compiler, linker, or Torch. It verifies the consistency of historical cold-build reports; it does not freshly inspect the unbundled cold objects or reconstruct numerical observations by execution. The independent public build/check entry is responsible for fresh build and native execution.

## Companions and portable probes

`companion/baseline/heptatorch/` and `companion/owned/heptatorch/` each contain the exact 13 modules used in the controls. Twelve modules are byte-identical. Only `_tensor.py` changes: a cached gradient result releases the extra reference acquired by the native getter without releasing its existing Python wrapper. The global wrapping method remains unchanged. The complete two-hunk patch applies forward and backward exactly.

The original probes are retained without edits, including their historical source-root literal. To create explicit relocated copies:

```sh
python3 -I -S -B relocate_probes.py --output /absolute/new/ownership-probes
```

The adapter writes `ownership13/probe.py`, `ownership5/probe.py`, both plans, and `frozen-v2/source/runner.py`. It replaces exactly one root token in each probe and verifies the full inverse; the runner and plans remain byte-identical. No original directory is populated. The saved reader also exercises this adapter under its output directory.

A native probe invocation uses:

```sh
python3 -I -S -B /absolute/new/ownership-probes/ownership13/probe.py \
  --profile /absolute/pinned.profile.json \
  --plan /absolute/new/ownership-probes/ownership13/plan.json \
  --output /absolute/new/ownership13-result
```

The profile schema is preserved in `evidence/controls31/input.json`: `bindings`, exact `modules`, and `products` named `build`, `image`, `manifest`, and `runtime`. A fresh execution must provide the real products and their actual byte pins. The original probes contain assertions and must run without Python optimization; do not pass `-O` or `PYTHONOPTIMIZE` to those children.

A fresh comparison checks every non-transport case field exactly, plus `frames`, `commands`, `requests`, and `responses`. The complete new `transport.json` must independently pass the frozen protocol reader; its own hash can differ because it records the fresh image path and current machine identity.

## Evidence layout

| Path | Meaning |
| --- | --- |
| `evidence/controls31/` | Frozen controller/input, current three session reports, and aggregate report |
| `evidence/baseline-reports/` | Original semantic and whole-wire expectations |
| `evidence/wire31/` | Full controls archive index, two carrier parts, and snapshot report |
| `evidence/cold-v1/`, `evidence/cold-v2/` | Original cold reports and full build JSON |
| `evidence/two-cold/` | Original comparison reader and 38-pair comparison report |
| `evidence/source-replay-report.json` | Exact source rewrite and whole-parent inverse evidence |
| `evidence/companion-source-inverse.json` | Complete frontend patch inverse |
| `evidence/companion-probes-git-readback.json` | Full immutable Git object readback map |

No numerical coverage outside these fixed controls, default frontend promotion, or completion of the full PyTorch rewrite is claimed.
