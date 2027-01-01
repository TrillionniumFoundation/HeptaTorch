# F64 Adam / AdamW state support for ranks 0–4

This isolated increment changes real HIA state admission and validation. It enables ordinary F64 Adam and AdamW parameters of ranks 0–4 while retaining the existing F32 rank 0–64 path. The numerical update remains in the existing native HIA implementation. The Python client only selects the newly admitted dtype and rank domain; it does not implement Adam arithmetic.

## Exact implementation

The parent runtime is 38b5a8b26f883d6de0a239994b9281fa911893681357752c238cfbb305b53bac, with PROFILE 118015 bytes / 9280af7b700c6be55c6ccc078e1815a0a60284fa2872f5fed3f1fcdfd73916e3. The candidate runtime is 15868752 bytes / fce3c16f1d1657c14f54b73fafa6974815951ec81f16f9eb2ea4406cffe787ac, with PROFILE 123645 bytes / 67f382160f55fc94efeb8505be4cc3b669dbda825f5eb33af173fa813193caf6.

Only three complete HIA functions change, all in scan3920v1_26: adam_public_state_command_r46_v1, adam_public_state_bind_r46_v1, and adam_public_state_tensor_r46_v1. Six exact edits add two blocks and 22 operations. All 4537 other function bodies, the other 63 complete units, public signatures, and original 14 caps remain unchanged. The complete runtime, unit, profile, and manifest inverses are preserved.

The command and bind gates explicitly admit F32 up to rank 64 or F64 up to rank 4. The state validator preserves the original F32 path and adds a bounded F64 moment path. The step scalar remains F32; every moment must have the same dtype as its parameter. Existing private-handle, kind, incarnation, geometry, shape, ownership, and reference checks remain active.

The active arithmetic route is adam_scalar67_apply → adam_scalar66_element → the dtype-4 scalar65 element/AMSGrad functions. It consumes the original 64-bit configuration. Existing F64 moment allocation, address calculation, zeroing, and gradient clearing remain unchanged. No width-4 helper was repurposed for F64.

The isolated 14-file client inherits the already validated duplicate-SGD client. Only optim.py changes. Its numerical methods and the other 13 files are byte-identical. F64 ranks above 4 remain explicitly refused in this increment; the separately developed high-rank successor has a different source identity.

## Completed observations and executions

The original client/image was first exercised through 12 lawful public cases: Adam and AdamW, ranks 0/4/5, F32/F64. The six F64 cases actually returned the original NotImplementedError; the report retains F64_Adam_compatibility=false. The six F32 constructors were accepted. The 24 public Owner audits and complete input-state observations remained valid. This is evidence of the original gap, not an F64 compatibility pass.

The candidate passed the original complete 113-member / 64-unit source gate. The measured source worker used 8.942717367 CPU seconds and 9.180241723 wall seconds under its original 60 CPU / 90 wall / 2 GiB component envelope.

A fresh native build compiled all 64 units and linked once under the original 600-second aggregate, 120-second per-tool, and 4 GiB address-space limits. It completed in 77.814310851 seconds. Its image is 16445440 bytes / c414114764ee30c3d9bd547b535aa69c0c8cf548c158aaae96c9defa08c9b439, below the unchanged 16777216-byte cap. This local build does not claim aggregate cgroup enforcement.

A new fixed Torch 2.15.0+cpu reference executed 24 cases and 216 lifecycle stages. Twenty cases cover F64 ranks 0–4; four controls cover F32 ranks 0, 4, 5, and 64. The cohort includes AdamW, AMSGrad, weight decay, maximize, transpose and gapped views, empty tensors, broadcast gradients, three update steps, zero_grad with both modes, an undefined-gradient step, and state-dict save/restore. The complete installed-site manifest and copied upstream sources/license are bound in the actual report. This was a new reference execution; earlier Adam cohorts were not reused as new results.

The same 24-case / 216-stage native cohort passed against that exact reference: 17189 public frames, 216 successful public-53 audits, and 72 actual Adam updates. It compares complete parameter, gradient, step, moment, and optional maximum-moment bits, strides, dtype, versions, storage/alias observations, options, and checkpoint identities. The native worker performs no numerical emulation. Actual aggregate child CPU was 38.82919 seconds, wall time 40.881439420 seconds, under the original 90 CPU / 120 worker alarm / 150 outer wall / 2 GiB bounds. The supervisor recorded exit 0, real stdout/stderr EOF, reaping, and no remaining owned process identities.

All executions use valid Tensor/API inputs. No damaged Owner or malformed wire tests are included.

## Portable exact source reconstruction

Run the frozen entry with a complete parent 113-file package and this evidence directory:

```sh
python3 APPLY_SOURCE113.v1.py --package /absolute/parent113 --frozen /absolute/this-directory --output /absolute/new-directory
```

The entry reads all parent members, applies the three exact complete HIA bodies, verifies the whole runtime and unit inverse, installs the exact candidate manifest/profile, and reads all 113 written files back. Only runtime, unit26, manifest, and profile change. Its actual independent reconstruction passed in 1.254764133 CPU / 1.333415570 wall seconds under 10 CPU / 15 wall / 256 MiB. It deliberately reports that it did not repeat the source gate, models, or native execution.

## Evidence boundaries

The core delivery contains full control sources, full before/after HIA bodies and unit26, exact manifest/profile, compressed full 2,876,788-byte source relation with complete inverse, complete source/build/input-binding reports, the isolated client14, complete original/ref/native cohort reports and terminals, and upstream license material. Original reader/preparation failures are retained. The large native object/image carrier and every application raw stream are supplied by subsequent additive custody ledgers; their core-stage pending flags are historical, not a claim that those bytes were already archived.

This increment does not grant global PyTorch compatibility, full SOURCE/Core admission, aggregate cgroup qualification, or arbitrary Owner correctness. Independent MACHINE64 readback is being handled separately for the same candidate image. It does not transfer results to the separate high-rank F64 successor.
