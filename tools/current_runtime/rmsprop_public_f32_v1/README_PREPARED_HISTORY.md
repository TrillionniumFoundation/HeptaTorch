# Public F32 RMSprop: isolated source and reference preparation

This candidate adds a public `heptatorch.optim.RMSprop` and the missing ordinary type-4 optimizer state import/initialization bridge. It does not change the current release, registry, default profile, or any previous runtime result.

## Exact source scope

The parent is the complete 113-file 8b83 package:
- runtime: 15,869,210 bytes, SHA256 `8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd`;
- PROFILE: 129,472 bytes, SHA256 `6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b`;
- 4,540 original functions, 64 units, all original 14 limits.

The current v2 HIA recipe changes one complete old body, `adagrad_previous_owned_optimizer_command`, by replacing its type-4 callee with `rmsprop_public_dispatch_v1`. Three new complete functions are added to unit26. Unit25, all original RMSprop arithmetic, all Adam functions, and every other old function remain byte-identical.

The prepared complete constructor propagates runtime, unit26, manifest and PROFILE, preserves the other 109 complete files, and invokes the unchanged complete ENTRY load/check/recheck machinery for both parent and candidate. The expected candidate population is 4,543 functions, 44,543 blocks, 210,586 assignment instructions and 64 units.

Unit26 is independently reconstructed as 174 declarations, 95 definitions, 79 imports, 2,190 blocks and 6,294 assignment instructions. Its whole inverse matches the original 454,076-byte unit. The new unit is 475,366 bytes / SHA256 `fd0eecc8e97ed3c94dd642c62438e14be555756b78721dab652c4f527bc98c17`.

The two state operations are ordinary opcode77 mode5 (bind four public state slots) and mode6 (lazy initialization). Existing mode1–4 publication remains unchanged. Binding retains the full original public/private identity, parameter dtype, rank, shape, UID, generation, distinct state-node and existing-key checks. State is step, square_avg, optional grad_avg and optional momentum_buffer.

## Client scope

The full old 43,041-byte optim.py is retained as an exact prefix. The 60,406-byte candidate appends RMSprop and its export; the other 13 client files are byte-identical. Its ordinary frame header is explicitly HTORCH03/version0 because the shared encoder otherwise chooses an Adam profile for opcodes71/72/79.

Supported candidate scope is CPU F32 parameters of ranks0–64, scalar hyperparameters and ordinary nondifferentiable execution. The initial state bridge binds F32 scalar step tensors and the fixed cases use the default F32 dtype. No claim is made for a changed global default dtype, F64/low-precision parameters, foreach, capturable or differentiable execution.

There is no Python implementation of RMSprop tensor arithmetic. Numerical updates, centered statistics, momentum, allocations and mutations remain native HIA.

## Actual and prepared evidence

- The original read-only source collection process56833 actually completed with exit0 and both EOFs. Its original call-inventory regex used a different attribute spelling and is not used as a call-closure proof.
- The immutable ZIP source reads verified complete selected members, DEFLATE EOF, CRC, SHA256 and Git identities.
- The independent V8 typed-SSA checker actually passed the four changed/new bodies, complete callee signatures, reachable blocks, entry/header agreement and typed branch arguments.
- The independent V8 whole-unit constructor and inverse actually passed.
- Full Python AST, original64 source checks, restored reference site and all numerical observations remain **not executed** at preparation time.
- No candidate native compilation or application has run.

Prepared histories are retained. The v1 source hook would create a reverse unit dependency; current v2 keeps the hook and three new bodies together in unit26. The v1 client had the shared Adam header; current v2 explicitly restores the ordinary RMSprop route. The initial full-source preparation inverse contained an empty-substring removal assertion; v2 fixed that. Current v3 also preserves the original inherited hard10-second CPU cap. None of these prepared predecessors is described as an actual execution.

## One-shot CI

The workflow `.github/workflows/rmsprop-source-reference-once.yml` triggers only when the fixed `ci-once-v1/TRIGGER.json` changes, or by an explicit manual dispatch. There is no schedule and no retry loop.

It restores the existing exact offline130 parent without running its image, prepares the isolated full113 candidate and client14, obtains ten fixed public wheels, verifies a new complete Linux CPython312 site, and executes the fixed ordinary Torch RMSprop20 reference once.

Source preparation retains10 CPU /15 wall /20 outer /256MiB. Reference retains90 CPU /120 wall /150 outer /2GiB, AVX2, all five thread variables1 and actual Torch thread counts1. Download and installation use separately reported bounded preparation. Each stage uses an actual systemd cgroup and captures actual memory limits, events, complete process streams, descendants and wait results. An RLIMIT_AS value alone is never labeled aggregate memory evidence.

The twenty cases contain nine ordered stages: initial; undefined-gradient step; first step; second step with closure; checkpoint restoration; zero_grad(False); next step; zero_grad(None) and no-gradient step; rebound-gradient step. Ordinary API exceptions, if any, are recorded with the resulting full tensor/state snapshot. A complete reference observation is not a native agreement result.

All stages and failures are uploaded. A successful source/reference job still leaves native65, MACHINE64 and real public RMSprop application comparison open. No old image is used to exercise the new state protocol.
