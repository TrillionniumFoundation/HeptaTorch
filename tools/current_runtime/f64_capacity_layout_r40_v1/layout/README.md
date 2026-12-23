# Exact layout transform for the current root64 source

This package converts the published c969 root64 source into the 64c1 capacity layout. All 3,963 function bodies, the complete 13,102,851-byte e88352e0 aggregate, all 13 client modules, CLIENT_INPUTS.json, and both build tools remain byte-identical. Exactly 934 whole functions change their unit owner. The 42-unit source call census changes from 32,701 to 32,257, leaving 511 of the fixed 32,768 call slots available. All 14 resource limits remain fixed.

## Apply and reverse

Use an absolute package path and a complete source reconstruction from main commit 1fb11b28e849cf9b287fbdb48d29faeb0c233e11. The input source must match every byte pin in CONTRACT.json.

```sh
python3 -I -S -B /absolute/package/apply.py --basis /absolute/root64-source --output /absolute/layout-source --inputs-sha256 a4fe3f49f8744a66da780631d7dfaabcbfe230a0bcbf969173dd1453e652e7dc
python3 -I -S -B /absolute/package/apply.py --basis /absolute/layout-source --output /absolute/restored-root64-source --reverse --inputs-sha256 a4fe3f49f8744a66da780631d7dfaabcbfe230a0bcbf969173dd1453e652e7dc
```

Each invocation requires a fresh output directory. It emits all 60 declared source files plus SOURCE_INPUTS.json and apply-report.json. The 14 frontend files are copied unchanged. The whole source, every unit prefix, definition order, global ABI, module DAG, resource limits, and call census are checked in both directions. All accepted source bytes and nine physical identity fields are rechecked before success.

CONTRACT.json fixes both complete source manifests and all 60 output pins. unit-layout.json.gz.b64 contains both complete ordered unit layouts and exact prefixes. OWNERSHIP.json lists all 934 owner changes. The complete manifests include the recorded display-name and expected-object metadata differences. functions.json is empty.

## Qualification boundary

The package qualification records real forward and reverse execution and compares every emitted source file with the independently prepared source and the original c969 reconstruction. TARGET_PRODUCTS.json supplies the separately cold-built 64c1 image, all 42 object pins, the new manifest, and source pins for the existing public cold and regression drivers. The transform starts no compiler, linker, native tensor session, or Torch process. Numerical qualification is recorded by the surrounding public driver; this source transform does not assert full PyTorch completion.
