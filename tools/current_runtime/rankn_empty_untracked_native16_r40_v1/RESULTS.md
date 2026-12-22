# Rank-N empty-gradient and untracked backward native implementation

This source packet retains the original 10 passing as_strided public autograd cases, adds two float32 empty-gradient cases, and adds four float32/float64 untracked backward cases at ranks 5 and 64. The fixed original population is **16/32**, with **32/32 lifetime checks** and exact full request/response replay. The original qualifier exits **2**, and all 16 remaining differences are preserved.

The HIA changes are exactly two whole function bodies: `stridedlayout60021_raw_scatter` and `backward_command`. The other 3939 bodies are byte-for-byte unchanged relative to parent runtime `e4ac96af7eebe3052b99bddb9ea3597cd41d44e23ebcae190dbc637878ca639e`. The cold build ran 41 compiler processes and one linker process, checks all 14 existing limits, and counted 32767 ELF external calls. No production numerical work is delegated to Python, NumPy, or PyTorch.

The empty-gradient path performs native initialization with the active deterministic/fill settings. A separate frozen Torch capture and real native run cover all four initialization mode combinations at ranks 5 and 64: 8/8. That capture is explicitly bound to v7, whose raw_scatter body is unchanged in v9. Environment alignment is recorded separately from the two implementation fixes.

The untracked path validates the complete native descriptor, dtype, requires_grad and graph-kind fields, then preserves explicit seed validation and exact shape/dtype checks before reporting the existing native no-gradient error. The unchanged frontend maps native status 12 to the captured RuntimeError. The v8 attempt that still passed only 12/32 remains in the evidence.

## Exact files and restoration

`SOURCE_INDEX.json` lists the complete repository-shaped runtime, manifest, compilation units, builder and 13 frontend modules. `EVIDENCE_INDEX.json` lists complete raw cold-build products, source and inverse reports, fixed reference capture, original native observations, full wire frames, process streams, and both original and recovered SDK records. Recovery queries are labeled as recovery; they are not reconstructed launch receipts.

Run with an existing absolute parent directory and absent output directory:

```sh
python3 -I -S -B restore.py --index SOURCE_INDEX.json --index-sha256 e91bd354b4c18739cbf3ddb75a9090ce85178f54ed70301db320d805f678b849 --output /absolute/work/native16-source
python3 -I -S -B restore.py --index EVIDENCE_INDEX.json --index-sha256 76ee95b98f46d1f173bf324cdb559b5605e64096e5851c5435e31984982e49cb --output /absolute/work/native16-evidence
```

The restorer verifies its own bytes, the explicit index digest, every carrier part, the complete compressed and decoded carriers, each complete file, exact membership, and input physical identity. It does not execute or modify restored source.

A clean native build uses the restored repository's existing builder with the established compiler and linker. The compiler pin is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker pin is `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`. The exact 8365-byte fixed original qualifier is preserved as `v9/qualification32-v1/source.py` in the evidence; the original request records retain the exact actual bindings.

This packet does not close the remaining 16 cases, the full upstream PyTorch surface, or the complete HIA rewrite. The retained failed population is listed in `contract.json`.
