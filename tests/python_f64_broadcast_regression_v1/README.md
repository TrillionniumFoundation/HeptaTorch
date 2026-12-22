# F64 scalar-broadcast native regression records

This packet checks the existing weighted F64 MSE173 and ordinary F64 DAG64 regressions against the scalar-broadcast VJP native change. It contains actual baseline and candidate captures, the complete request/response streams, frozen observers and fixtures, reference observations, both tested Python client populations, and native source/build records.

The final candidate is native image `7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a`. The baseline is image `aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f`.

## Actual results

| Population | Baseline | Candidate | Frames per capture | Policy |
| --- | ---: | ---: | ---: | --- |
| Weighted F64 MSE, current 12-module client | 173/173 | 173/173 | 23,388 | Exact finite/infinite words and signed zero; NaN class; exact metadata, ownership, warnings and exception class |
| Ordinary F64 DAG, original frozen 11-module client | 64/64 | 64/64 | 8,363 | Original case assertions, `rtol=atol=1e-13` |

Each MSE run compares 69,937 semantic fields, including three backward traversals. Both native captures have 237 clean sessions and 31,751 complete frames. The two captures together contain 474 actual native sessions and 63,502 original frames. Offline replay runs are reported separately and do not count as additional native execution.

The MSE population uses the combined current client with `nn.py` SHA256 `1cb6afdfa5c7912569ec2b476e149471982f319f1af5485eecc4437ba2ab466f` and `_functional.py` SHA256 `3ff995eac382ebf3a624c680f3cc7aae91179ba5afec7f951df34e22dca3daa3`. DAG64 keeps its original 11-module client; it does not establish new-client coverage.

## Recheck the saved records

Run from the repository root with a standard Python interpreter:

```sh
python3 -I -S -B tests/python_f64_broadcast_regression_v1/verify.py \
  --output /tmp/heptatorch-f64-broadcast-regression-replay
```

The output directory must not exist. The verifier checks the complete compressed archive identity, safely restores all 4,596 regular files, verifies the per-capture file inventories, and executes the unchanged frozen observers and wire parsers. Only the captured MSE profile's binding path is relocated; a whole-JSON inverse records that change. Every complete outgoing request is reconstructed, and every saved native response is parsed.

This command does not start a native tensor process, import Torch, or compile HIA. It needs no native image or Torch installation. The actual native image is identified by hash and is distributed through the associated native implementation packet, rather than duplicated here.

## Included evidence

`evidence/regression-records.tar.xz` is 1,696,768 bytes with SHA256 `b2f560b6d6a6fd4ab9b4b2fb37f58889ea00bf874c4b4a754fcada2e8673c298`. It expands to 114,743,799 bytes of regular file content. `evidence/receipt.json` binds the archive, reports, source verification script, and original lossless recompression receipt.

The archive preserves:

- Both complete live captures and their original transport terminal records.
- Both complete replay runs and independent portable replay checks.
- The frozen MSE173 source, plan, and original Torch reference.
- The unchanged DAG64 cases, original case assertions, and frozen client.
- The actual current client, native runtime source, manifests, and build reports.
- The selected-source recovery receipt from the existing Joint3892 scientific archive.
- Independent Torch graph-layout observations and pinned upstream source pointers explaining the sum dispatch, signed zero, and multiplication-before-reduction decisions.

The upstream CPU can report AVX512 capability while this pinned sum kernel dispatches through AVX2. The review includes the `REGISTER_DISPATCH` macro and dispatch fallback evidence, rather than inferring a vector width from CPU capability alone.

## Scope

These are regression results for the bounded scalar-parent VJP change. They do not prove complete PyTorch compatibility, an unbounded `sum_to` implementation, a new GPU backend, or complete replacement of PyTorch. General non-scalar reductions outside the demonstrated native scope remain separate work.

