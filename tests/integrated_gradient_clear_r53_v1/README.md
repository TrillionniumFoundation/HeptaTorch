# Integrated-image gradient-clear follow-up

This adapter preserves the complete six-case loop from `tests/page_cursor_native_r53_v1/probe_grad_clear.py`. It binds that original controller and its page-cursor helper by SHA256, uses the helper at its original repository path, and accepts an explicit successor ELF hash. `ADAPTATION.json` records the exact changes and verifies byte equality of the complete case loop. Every output retains the original probe and helper source bytes.

On the combined `f2b4a1a5...` image, both complete clients pass **4/6**: Half-to-F32 and BF16-to-F32 at rank 5, plus C64-to-C128 and C128-to-C64 at rank 1. Clearing succeeds, the getter returns None and the final native ownership audit succeeds. The two rank-5 complex cases fail during construction with `TypeError: only floating-point tensors can require gradients`; they do not reach the cast or gradient-clear operation.

The same image separately passes all four unchanged shared-gradient cases in each client, preserving the original `tests/gradient_state_r53_v1/shared.py` controller and plan. These eight results are separate from the six-case clear probe and the fixed 680-case integration population.

`evidence/GRADIENT_SUPPLEMENTS.tar.xz` retains all 162 original files from the 20 processes. Independent readback checks 744 actual frame pairs, 16 successful process endings and the four recorded aborts caused by the construction failures. Those aborts retain exit code -15, `clean_eof: false` and a missing transport-level final binary pin; they are not reclassified as clean exits. The archived outer reports separately retain their actual input identity checks.

Run the adapter against a fully indexed successor client and its exact image:

```sh
python3 -I -S -B tests/integrated_gradient_clear_r53_v1/run.py \
  --client /absolute/candidate/client14 \
  --native /absolute/native/heptatorch \
  --expected-native-sha256 f2b4a1a55586f9ea7cc0a5714e7457cf871da9f6f3139ba05f71b5d7034c6ad7 \
  --output /absolute/fresh-clear-results
```

Repeat with the canonical client and a fresh directory. A nonzero exit remains required whenever any declared case fails.
