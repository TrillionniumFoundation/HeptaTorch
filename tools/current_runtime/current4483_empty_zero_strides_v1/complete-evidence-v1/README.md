# Complete zero-stride evidence archive

The original Mac six-case run, all 149 controls and the complete 64-unit application now have their whole compressed evidence archive in Git. The archive is 7,157,172 bytes, SHA256 `d99c7adb040a21630d70609648a065606b0d243c26612a015bed4fa35e49b70c`. Its 422 original files include 411 complete gzip streams and 380,239,459 decoded gzip bytes.

Root read all 110 same-version host pages, checked the final EOF and complete archive digest, wrote 14 immutable Git parts and reread every full Git body. The included restorer then actually reconstructed the archive from those parts, checked the single XZ stream, reread all 422 tar members and decompressed every gzip through CRC/ISIZE and EOF. [ROOT_ACTUAL_RESTORATION.json](ROOT_ACTUAL_RESTORATION.json) and its complete terminal result record that successful run.

To reproduce the lossless restoration, run from this directory:

```sh
python3 -I -S -B RESTORE_ARCHIVE.py --output /tmp/HeptaTorch_empty_zero_complete.tar.xz
```

The output must not already exist. INDEX.json records every original member; TRANSPORT.json fixes every part and the whole archive. PACK_COMPLETE_EVIDENCE.py and ORIGINAL_PACKAGER_PROCESS.json retain the actual producing-host packaging operation. This operation did not rerun the model or the compiler.

The [original repair and resource results](../README.md) retain their original scope. The Mac run has no enforced address-space qualification. The separate Linux six-case result remains functional PASS and resource admission FAIL. Complete evidence custody does not change those resource results or grant native/full SOURCE qualification.
