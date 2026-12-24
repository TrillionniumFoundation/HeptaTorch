# Softplus with the frozen ordinary F32 API and Mish runtime

This package restores the complete HIA source, its active clients, the original toolchain, and complete inverses to three frozen donors. The restored source rebuilds the exact native image below.

| Item | Value |
| --- | --- |
| Runtime functions | 4,352 |
| Compilation units / cold processes | 64 / 65 |
| Source files / active client files | 82 / 14 |
| External calls and object relocations | 23,885 |
| Native bytes | 16,756,736 |
| Native SHA-256 | `7f8c2cf8d2c71582471d124bb752ff422567130c44a1eb5a37e6b8cc6acbe986` |
| Remaining original image budget | 20,480 bytes |

## Change

The parent is the frozen ordinary F32 API plus Mish runtime. This increment changes the four existing Softplus forward/backward functions and the native gradient-node query, adds four Softplus helpers, and changes two client files. The real Softplus operation remains kind 70. Query class 32 exposes the observed `SoftplusBackward0` type and preserves held object identity.

Eleven existing Mish logarithm and floating-point functions are reused with the same complete bodies, names, typed signatures, and owners. The new helpers retain the original finite arithmetic and threshold branches while selecting the actual 32-lane path and local IEEE operand order. The clients connect the real gradient-node class and module representation.

All existing owners, typed ABIs, and all 14 original build limits are preserved. Unit 05 uses 8,188 of its 8,192 permitted instructions. Unit 15 replaces one unused declared import, `native_rsqrt_scaled_seed_stride`, with the called Softplus phase helper. The old function and all real callers remain unchanged; complete inverses restore its original declaration.

## Restore and reproduce

Use Python 3 on the original Linux x86-64 build platform. Every output directory must be new.

```sh
python3 -I -B -S verify.py
python3 -I -B -S restore.py --output /path/to/restored
python3 -I -B -S rebuild.py --root /path/to/restored --output /path/to/rebuilt
```

Restoration checks every shard, both complete archive extents, every content blob, and every restored member. The cold rebuild uses the unchanged builder, compiler, linker, and stack inspector. It compares all 64 objects and the final image with the original complete byte identities. No historical object is reused, and the resulting runtime is not executed by these commands.

The HIA candidate is under `source/rendered/basis`; runtime callers should use the active interface under `source/client14`. The source tree's embedded historical client copies remain part of its exact 82-file identity.

## Complete inverses

Each target reconstructs all 82 source files and all 14 clients with the donor's original bytes.

```sh
python3 -I -B -S /path/to/restored/source/RECONSTRUCT.py /path/to/restored/source mother /path/to/mother
python3 -I -B -S /path/to/restored/source/RECONSTRUCT.py /path/to/restored/source softplus /path/to/softplus
python3 -I -B -S /path/to/restored/source/RECONSTRUCT.py /path/to/restored/source cb9 /path/to/cb9
```

The targets restore the ordinary F32 API plus Mish mother, the independent qualified Softplus donor, and their common ordinary F32 API ancestor. Whole function bodies, function order, unit declarations, manifests, and client versions are covered. All three inverses and a complete independent cold rebuild were actually executed when sealing this package.

## Qualification and evidence

This exact image passed the original frozen Softplus 200 cases, including 200 ownership checks and 200 complete fresh wire replays. Inputs, references, comparator, CPU contract, and tolerance policy remain frozen. The added API scope covers ordinary F32 functional/module Softplus, fixed ranks through four, parameter and error-class behavior, and first-order autograd; it does not enumerate every possible configuration.

`QUALIFICATION_SCOPE.json` binds these results to this image. The broader same-image qualification ledger, full result projections, control identities, and preserved failure history are being prepared for the separate `ordinary_f32_api_softplus_mish_evidence_r46_v1` namespace. This frozen source namespace records its own bound Softplus qualification. Parent-image scores are not substituted for actual tests of this image.

## Public metadata

Source and active-client bytes remain exact. Public inverse metadata uses placeholders for local provenance paths; `PROJECTION.json` records distinct original and projected identities. Private originals are retained. Every decoded payload was scanned. `PUBLIC_FILES.json` and `verify.py` bind the complete frozen namespace, with the manifest's own hash explicitly excluded.

This is a bounded implementation and qualification milestone. It does not claim a full PyTorch rewrite or closure of every remaining blocker.
