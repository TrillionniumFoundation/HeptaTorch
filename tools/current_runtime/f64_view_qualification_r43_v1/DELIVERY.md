# Original F64 qualification and complete evidence delivery

The [qualification report](README.md) preserves the original 1,175-session result on native image `b2f3dfcf...`: 1,174 passed and one historical packet-control assertion failed. All 1,175 result dictionaries replay exactly. The separate 19-slot protocol migration passed. The complete source and scope are recorded there and in `SUMMARY.json`.

The complete evidence archive is stored in two exact byte volumes because its base64 representation exceeds the publishing connector's request-size limit. `VOLUMES.json` pins each volume and the original concatenated archive. No archive member or original observation changed.

Reconstruct the archive into an absent file, then run the unchanged complete payload verifier:

```sh
python3 -I -S -B restore_volumes.py --output /absolute/new/complete-native-evidence.tar.xz
python3 -I -S -B restore_evidence.py \
  --archive /absolute/new/complete-native-evidence.tar.xz \
  --sha256 791467238896a72ed807a4bc24f7cedd36751750b82c469427e7b1ef5213a4d2
```

The output parent directory must exist. The reconstructed archive is exactly 16,092,532 bytes and retains SHA-256 `791467238896a72ed807a4bc24f7cedd36751750b82c469427e7b1ef5213a4d2`. It contains all 17,654 recorded paths. The original `PACKAGE_INPUTS.json`, `README.md`, controllers and receipts are copied byte-for-byte; `PUBLICATION.json` describes this additional transport layer.

This delivery records results for its exact paired R43 image. Successor images require separate execution and qualification.
