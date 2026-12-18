# L1 public loss: exact exceptional-value arithmetic

This package composes a 3,602-function HIA runtime from the complete 3,595-function parent `44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15`. The generated source is 11,625,678 bytes with SHA256 `7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00`.

The public-loss wire publishes its result tensor before emitting metadata. Three local arithmetic helpers preserve the sign and payload of NaNs and the invalid-operation result of empty means: the L1 scalar subtraction calls the existing exact subtraction primitive, and L1 reduction calls the existing exact addition and division primitives. The local binary and reduction implementations retain the original allocation, layout and autograd recording. All other original arithmetic routes remain byte-for-byte unchanged. Complete inverses bind the old whole functions, composer, builder and verifier.

The current descriptive interface is [interface-effective.json](interface-effective.json). It corrects the historical 3,599-function/prequalification metadata retained in the locked `interface.json` input. The original locked file remains byte-identical for build reproduction; the effective interface records the actual 3,602 functions, three local forward-math helpers and this exact public192 qualification.

## Reproduce the source

Obtain the exact parent above using the checkout parent-source reproduction chain, then run:

```sh
python3 -I -S -B tools/current_runtime/l1_loss3602_v3/compose.py --parent /absolute/path/to/parent3595.hepta --output /absolute/path/to/new-source-directory
```

The composer checks all locked inputs, complete parent reconstruction, the function population, call ABI, dense parser, DAG, SSA slots and the original negative controls. The frozen build inputs are in this directory. The exact H execution controller and requests are retained under `evidence/`.

## Executed qualification

The paired native build used 31 units and compared all 100 products from two full builds. The resulting image is 13,135,872 bytes, SHA256 `a5689d0de599d205497080c032c0493129971f77a54b8996ef6b13e1350187c6`. The original process and resource limits remain in force; the resource wrapper recorded 40 samples.

On that exact image, the original 192-case F32 public L1 matrix passed 288 backward cycles, 1,680 snapshots, 20,160 field comparisons and all 6,624 protocol frames. Of 6,146 F32 words, 6,142 match exactly and four meet the original finite-value tolerance (absolute 1e-6, relative 1e-5). NaN payload/sign, signed zero and infinities remain exact comparisons. No case, expected result or tolerance was changed to obtain this result.

The previous image had 32 strict forward-value mismatches: eight empty means and 24 NaN-payload cases. Its failed comparison and all 1,381 native observation files are preserved in `tests/l1_loss3602_public192_v3/evidence/strict-v2-failure/`. The original complete fixed reference remains in `tests/l1_loss3599_public192_v2/evidence/complete-reference-v1/`.

The public-matrix evidence is under `tests/l1_loss3602_public192_v3/`. This qualification is for this source, image and recorded matrix. Full PyTorch parity, the independent Owner gate, GPU, distributed execution and other untested loss dtype variants remain separate open work.
