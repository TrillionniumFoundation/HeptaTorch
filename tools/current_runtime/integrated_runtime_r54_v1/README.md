# Unified HIA runtime source, R54

This increment composes the exact Parameter alias-span repair, native Module gradient control, Module truth-value/replica behavior, and named SGD semantics into one complete source110 tree. Numerical work remains in HIA. It changes five existing HIA functions, adds three helpers, and changes five complete Python client modules. The original 64 physical units and all fourteen resource limits remain unchanged.

The completed source composition has 4,466 aggregate HIA functions, 44,268 blocks and 211,833 instructions. The original independent source validator, complete module dependency graph, declaration uniqueness, original SSA bound and full operand/CFG/call-signature checks pass. Maximum SSA slot is 2041. The final source index is `2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e` (22,935 bytes).

The producer reconstructs all 110 files of the original base and three independently frozen sources: Parameter span `b90a9752`, Module client `04c730b5`, and SGD `5fd93123`. It also reconstructs the recovered complete Module native-function recipe. All five inverse targets are compared byte for byte across the entire tree. Existing native ABIs and complete external declarations are preserved. Explicit physical import ordering preserves the exact span parent while checking the entire required-callee population.

## Reproduce the complete source

Run from a checkout containing the published R53 source package and original validation components:

```bash
python3 -I -S -B tools/current_runtime/integrated_runtime_r54_v1/restore_base.py --output /tmp/heptatorch-r54-base
python3 -I -S -B tools/current_runtime/integrated_runtime_r54_v1/compose.py \
  --base /tmp/heptatorch-r54-base \
  --recipe tools/current_runtime/integrated_runtime_r54_v1/PATCH_SPEC.json.xz \
  --recipe-sha256 65f502077cb888070ab1476de7b87f31bf7a097e20550e5a054ce4b19ed2fc29 \
  --output /tmp/heptatorch-r54-source
```

Use fresh output paths and unoptimized, isolated Python version 3.12 or later. The restore utility checks every member of the original 110-file archive and binds the composition index separately from the R50 package index. `prepare.py` records the whole-function and client preimages used to freeze the self-contained recipe. Normal reproduction needs no uncommitted branch or former cloud workspace.

## Evidence and scope

The actual ai395 composition completed in 14.108 seconds with exit 0, both streams at EOF, and empty stderr. Evidence preserves complete validator outputs, all input identities, every inverse, physical-unit records, and both rejected preparation attempts. The first attempt rejected changed external-declaration ordering in the span reference. The second rejected an unnecessary rename of external formal parameters. The final producer preserves both exact import order and existing declaration bytes; both checks remain enforced.

The earlier cloud workspace became unavailable. The Module recipe's seven entire function bodies, specification, and partition were recovered and matched to their previously fixed complete SHA-256 identities. The original `d02ac308` full source index was not recovered. This increment uses independently recovered published sources and actual ai395 results.

This increment qualifies source composition and static HIA constraints. Native qualification, the complete original SOURCE semantic gate, the original 3,043-case suite, and full PyTorch subsystem completion require results bound to this exact source and its new cold-built image.
