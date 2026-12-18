# Complete checkout reconstruction of the 3395 runtime

This source controller reconstructs the exact 11,117,635-byte HIA runtime `fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795` from ordinary repository files. It preserves all 759 frozen inputs of the original portable3335 producer and executes that complete ancestor chain, the original F32 nonleaf3348 producer, and the original integer-Q60 tanh3351 producer.

The complete training delta contains 11 replacement functions and 44 additions. It reproduces both historical training3271 and training3368 source identities from fresh checkout-produced parents, with exact whole-parent inverses. The final join is a ten-edit path relocation of the original 3395 composer; `join-inverse.json` recovers every original byte. All original whole-source, disjointness, SSA-slot, call-ABI, DAG, ScalarType route, and read-only closure checks remain active.

Run from an unmodified checkout with Python 3:

```sh
python3 -I -S -B tools/current_runtime/portable_training_f32_3395_v1/compose.py --output /tmp/heptatorch-portable3395-source
```

The output directory must not exist. The controller records complete original-supervisor requests, terminal records and stdout/stderr for each phase. The original 2400-second per-phase bound is retained. All inputs are checked before and after execution. No historical host aggregate is opened; historical paths in frozen provenance are mapped explicitly to freshly reconstructed source or unchanged repository input files.

The principal outputs are `aggregate.hepta`, `source-admission.json`, the complete final `source/source-admission.json`, and all intermediate whole-parent inverse reports. Source reconstruction does not itself grant native build or numerical qualification. The original training producer chain is represented by its complete HIA delta and exact reconstructed source identities; it is not reported as rerun. Full PyTorch acceptance remains HOLD until its separate complete contract and subsystem gates pass.
