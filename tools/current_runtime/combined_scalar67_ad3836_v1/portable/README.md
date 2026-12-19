# Portable joint3836 inputs

`prepare.py` restores the complete frozen compiler/runtime inputs into a new directory. It verifies all 1,225 archived originals (319,770,636 bytes), all 66 paired products through the original restorer, and the complete 36-file joint source package. All original modes are restored explicitly; the checkout remains unchanged.

Run with Python 3.11 or newer from a checkout containing the committed cold archive and joint source package:

```sh
python3 -I -S -B tools/current_runtime/combined_scalar67_ad3836_v1/portable/prepare.py \
  --output /tmp/heptatorch3836-inputs
```

The output `report.json` gives the explicit parent, step source, source package, build basis, compiler and linker paths. Historical `/run` paths are only keys in the pinned archive mapping. The command creates all actual inputs below the requested output directory.

This preparation runs the unchanged archive restorer under the original process supervisor and its 1200-second limit. It does not execute HIA compiler, linker or runtime programs, and does not sample Torch. Its preparation success is separate from the pending combined source/build and numerical qualification. The forthcoming public build entry uses these recovered paths and preserves the original paired-build limits.

Use a new output directory for each attempt. Failed output is retained for inspection.
