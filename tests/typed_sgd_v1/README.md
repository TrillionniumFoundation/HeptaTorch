# Typed functional SGD: independent actual-Torch gate

This package freezes 120 raw16 input cases and compares a native functional SGD step with separately executed, pinned official CPU Torch. It does not qualify an owned optimizer object, momentum, weight decay, Nesterov, other dtypes, or the full PyTorch rewrite.

## Recovery and execution status

These source files were recovered after the execution environment reset. The recovered cases.py and reference.py hashes exactly match the producer hashes recorded by the earlier successful actual-Torch collection. The restored run.py has the original 26,446 bytes and 437 lines and passes Python AST parsing.

Before that reset, the actual Torch collector completed all 120 cases, 480 defined-gradient updates, and 240 None-gradient steps. Its observation and installed-member files were not preserved remotely before the environment was lost. They are therefore unavailable as replayable evidence in this commit. CI must collect a fresh, complete 120-case reference from these sources. No reconstructed observations or arithmetic-model substitute are included.

The first native candidate, ELF SHA256 2281e8c8b7ac91c98bd2169bf998ba6acf46f2d9531d647f3f443e875ba89a5f, failed the initial None-gradient step because it replied with opcode 220 instead of 228. The preceding setup, actual-reference image checks, and eight invalid-command rollback controls completed. No native SGD numerical update passed in that run.

The corrected candidate was cold-built as ELF SHA256 b9a54684f54c0211fd4e74aa3a1694c080b4bee11e6c62ab2bf77667cdb23022 from source SHA256 8f069e3222b7abc0060feeb88b09f4bf70efb21bb9889bd2388dd933165b895d. The environment disconnected before its test process could start. This commit does not claim that candidate passed.

## Fixed inputs and actual oracle

The population SHA256 is:

    57799bcfd49c57d4a5607898b81e8aebce2be5fc552328723eda90a1089fd5aa

The 120 cases cover Half and BF16, ranks 5 and 64, four updates per parameter, retained old gradient objects, an identity view alias, and None-gradient steps before and after the updates.

| Category | Cases |
| --- | ---: |
| Normal inputs, including zero elements | 44 |
| Rounding witnesses | 24 |
| Nonfinite gradients | 24 |
| Zero learning rate with nonfinite gradients | 12 |
| Small learning rate | 12 |
| Nonfinite parameters | 4 |

Element counts include 0, 1, 15, 16, 17, 31, 32, 33, 63, 64, and 65. Learning rates are supplied by exact binary32 words. The reference executes torch.optim.SGD with foreach=False, fused=False, momentum=0, dampening=0, weight_decay=0, nesterov=False, and maximize=False. It records actual parameter, alias, current gradient, and retained-gradient raw16 bits and metadata at all 12 events. No arithmetic model computes expected output.

The oracle is Torch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with AVX2 dispatch and one CPU thread. The complete official cp312 manylinux_2_28_x86_64 wheel must have 209,530,490 bytes and SHA256:

    0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3

The reference checks the complete official wheel and all 12,567 immutable installed members before and after execution. The native runner requires the full 120-case reference even when a native diagnostic selects a subset.

## Native scope and ownership checks

The native operation is:

    (228, 1, 1, parameter_token, learning_rate_f32_bits, 0, 0, 0)

A defined-gradient step returns opcode 228, value 1, and an empty payload. A None-gradient step returns opcode 228, value 0, and an empty payload with the entire Owner unchanged.

The finite candidate scope is dtype 5/6, ranks 5 through 64, dense parameters with offset zero and a gradient bound by the 220/221 family. The test installs each actual input gradient through native view backward using an offset, noncontiguous seed. It keeps all four published gradients alive, verifies their raw bits and independent storage, and checks the parameter/view/gradient identities and exact live ownership tables.

For every update, a batch containing a valid SGD step followed by an invalid command must roll back the complete Owner, including its pointer and length. The successful step must change only parameter data bytes and the shared Version counter, incrementing that counter exactly once. Descriptor state, alias saved Version, gradient objects, geometry, allocation state, references, and every other Owner byte are compared unchanged. Each case also has eight invalid-command controls and verifies complete reclamation.

The --finite-nonempty option selects exactly 76 cases. A successful subset report has complete120=false and lists every unexecuted case. Empty parameters and nonfinite input support remain open until the complete default population executes successfully. Passing this functional step does not qualify optimizer-owned state.

## Commands

Run from a complete repository checkout. The pinned environment must already contain the verified official CPU Torch wheel and its normal dependencies. Preserve the virtual-environment interpreter path; do not resolve its symlink to the base Python executable.

Collect a new complete actual reference:

    "$TORCH_PYTHON" -I -B tests/typed_sgd_v1/reference.py \
      --wheel "$TORCH_WHEEL" \
      --output "$FRESH_REFERENCE"

Run a first native diagnostic against that actual reference:

    python3 -I -S -B tests/typed_sgd_v1/run.py \
      --binary "$FRESH_SGD_ELF" \
      --reference "$FRESH_REFERENCE" \
      --case d5-r5-n1-rounding \
      --output "$FRESH_FIRST_CASE"

Run the explicit finite, nonempty candidate scope:

    python3 -I -S -B tests/typed_sgd_v1/run.py \
      --binary "$FRESH_SGD_ELF" \
      --reference "$FRESH_REFERENCE" \
      --finite-nonempty \
      --output "$FRESH_NATIVE"

Omit --finite-nonempty and --case to execute all 120 native cases. Alternatively replace --reference with --torch-python "$TORCH_PYTHON" --wheel "$TORCH_WHEEL" --require-torch to collect fresh actual observations in a subprocess. A failed actual process is fatal; there is no fallback.

Every output directory must be new. The runner stores request/reply transport records, call and event records, complete Owner snapshots in the content-addressed store, the exact current producer files, and a report tied to the executed ELF SHA256. A failure remains a failure and does not publish a complete-population success.

## Exact dependencies and recovered source identities

The reference uses tests/unified_owned_sgd_v1/gate_support.py for official-wheel custody, which in turn uses tests/rankn_expand_v1/reference.py and compatibility/pytorch-official-wheel-members.json. The custody helper and its dependencies must be present in the checkout before CI collection. They are separate maintained packages, not numerical oracles for this test.

Native transport and physical Owner decoding are reused from tests/typed_backward_branching_v1/run.py and its pinned dependencies in tests/typed_view_vjp_common_v1/original. The borrowed runner is required to have SHA256 1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58. The content-addressed Owner writer tests/rankn_views/owner_cas.py is required to have SHA256 7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b.

| Source | Bytes | SHA256 |
| --- | ---: | --- |
| cases.py | 5,204 | 3d9c10f407284bf456d61c955437a14c61aea82b7f1f2cfc5755093fc847e733 |
| reference.py | 8,974 | 5f589800a6dd61b3fded6438812c51b0eabae551884393c4541ed845e984c120 |
| run.py | 26,446 | 545299fdc7bca99a2a1f1355a14bb572deaec32a835f4a6972f3347d3e6d1a65 |

These are source identities, not evidence of a completed native or fresh-reference run.
