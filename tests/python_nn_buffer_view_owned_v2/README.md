# Buffer, F64 views, and owned gradients

Real oracle: PyTorch 2.15.0+cpu, build d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Tensor bytes, layouts, Storage aliases, versions, leaf state and Python identity are compared directly.

## Qualification

| Variant | Native image SHA-256 | Real-oracle observations | Native-only controls |
| --- | --- | --- | --- |
| isolated12 | c0c8bd1f38defb94730727c9c1d399921d6b22bc5d440768763b12e2f89b883f | 88 Buffer + 12 Storage/Version + 10 direct view + 12 repeated-gradient: **122/122** | Upstream 31 protocol sessions; 8 atomic-reference cases |
| current13 | db8ee65f7864464b40bc52f31efbf567769f1014519f7a43bcdfff1725238f54 | The same fixed **122/122** observations | 8 atomic-reference cases; 4 frozen release orders |

Final 13-module manifest: c6913ec5f49a0917f3b48c131d67330bfb49f6c3e1e0ae4418eeb80f1168eb82. The same 122 oracle inputs are reused across variants.

The direct-view and repeated-gradient cases include read-only object counts. Every final count reaches the independently calibrated initialized state: **Tensor 0, Storage 1, Version 0, Weak 0, Saved 0, Hold 1**. Two ordinary create/release cycles establish the persistent arena objects. Atomic controls and final release orders reach the same state.

## Changes

Buffer construction returns a detached plain Tensor with marker and persistence attributes, preserves requires_grad, and shares Storage/Version ownership. Fixed cases cover registration, persistence truth values, legacy overrides, state dictionaries and complex aliases. Empty construction uses an explicit native session.

Native F64 reshape/transpose chains use real DAG nodes and the established opcode-159 route. Inverse gradients preserve layout and ownership. The collector validates held views after queued siblings are collected, preserving existing validity checks.

The getter repair is copied byte for byte from the published grad_owned_f64_dag_r39_v1 capsule. Every successful nonempty getter owns one public reference. The frontend releases the extra reference when the existing Python wrapper is reused. OWNERSHIP.md records routes, causal evidence and rollback controls.

## Verification and replay

The archive includes complete clients, fixed workers, references, runtime sources, build metadata, raw qualified wire streams, process records, exact deltas and historical counterexamples. The index pins every member.

```sh
python3 -I -S -B verify.py --output /absolute/path/to/new-verification.json
```

This verifies all bytes, oracle comparisons, lifetime gates and qualified frame pairs without executing native code or PyTorch.

To execute the original 110 observations plus 12 gradient observations and 8 atomic controls using the exact native products:

```sh
python3 -I -S -B replay.py --variant current13 \
  --image /absolute/path/to/cold/heptatorch \
  --runtime /absolute/path/to/cold/runtime.hepta \
  --manifest /absolute/path/to/cold/manifest.json \
  --build-json /absolute/path/to/cold/build.json \
  --output /absolute/path/to/new-replay
```

The replay checks archive and product identities, materializes the fixed inputs, preserves new wire traces and compares with frozen real references. It requires no private working paths. Outputs must be new.

## Scope

Historical rejected view routes, the unqualified opcode-111 workaround, intermediate numeric failures and ownership failures remain identified as historical evidence. Qualified-session counts exclude those failures.

The current client recognizes status 12 for a separate gradient-mode change. These native images do not contain that proposed refusal, so its qualification remains separate. These results apply to the exact recorded client/native pairs; project-wide full-PyTorch completion gates remain open.
