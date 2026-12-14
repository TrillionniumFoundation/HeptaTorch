# Complete scalar1893 original execution records

These two ordered parts contain one complete XZ-compressed tar archive. The archive has 3,042 original files, 206,850,582 original bytes, and one embedded manifest. Every original byte, mode and member name passed archive readback; every live original was rehashed after packaging.

The complete archive is 8,682,932 bytes, SHA-256 `904452f69532e8be3f44ad12d58716590fd4bf273d07bf00ce68e6bec1c59689`. `archive-index.json` records each part and the external compressed manifest. `READBACK.json` is the actual original packaging receipt.

## Verify and inspect

Run this from a checkout containing both parts:

```sh
python3 -I -S -B evidence/scalar1893-v1/verify_archive.py
cat evidence/scalar1893-v1/scalar1893-complete-originals.tar.xz.part01 \
    evidence/scalar1893-v1/scalar1893-complete-originals.tar.xz.part02 > scalar1893-complete-originals.tar.xz
tar -tJf scalar1893-complete-originals.tar.xz
```

The verifier consumes every member without extracting or executing archived programs. After verification, the tar can be extracted into a new directory for inspection. Absolute paths in historical build receipts identify the original workspace; `bound-inputs/` retains their complete bytes. Moving a receipt does not recreate its original process or inode. A fresh qualification uses the committed builder and matrix with new output directories.

## Retained originals and qualification limits

The archive includes both complete cold builds and their supervisors; the first successful full matrix; the second successful full matrix with the added late-transaction, stale-handle and dtype controls; both complete raw native traces and Owner stores; the complete fixed historical reference; every original bound source/build input; the exact launcher programs; and the new production HIA and test source as it existed during qualification.

The initial small smoke harness failed because it compared the outer Owner backing pointer across a successful transaction. The actual Owner bytes remained identical. Its available request, response, Owner and diagnostic records are retained, but the child terminal receipt was not collected. That run remains unqualified. The full successful runs use complete explicit child termination receipts. Production HIA did not change to accommodate the failed assertion.

The independent static review, this publishing index and verifier, subsequent CI wiring, and publishing documentation were added after the original archive was frozen. They are retained as ordinary Git source files and do not rewrite the original execution inventory.

The qualified scope is stated in [the implementation README](../../tools/current_runtime/scalar_i64_decimal_v1/README.md): 44 of the complete 48 original fill cases, complete decimal-parser controls and full physical replay. Four differentiable-view cases remain HOLD. No whole PyTorch compatibility or inherited clone1888 numeric qualification is claimed for this new executable.
