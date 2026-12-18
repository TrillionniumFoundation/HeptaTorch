# Exact JSON with preserved decimal tokens

`exact_json.py` provides two pure-data APIs:

```python
from exact_json import parse, encode, TokenDecimal

value = parse(b'{"amount":-0.0,"precise":1.2300e+02}')
assert value["amount"].token == "-0.0"
assert value["precise"].token == "1.2300e+02"

compact = encode(value)
pretty_with_lf = encode(value, pretty=True) + b"\n"
```

`parse(raw)` accepts JSON bytes/text through the standard Python JSON parser. Integer tokens remain Python `int`. Decimal and exponent tokens become immutable `TokenDecimal`, a `Decimal` subclass that stores the original token in `.token`. Duplicate keys, including escaped equivalent keys, and `NaN`/`Infinity` constants are rejected.

`encode(value, pretty=False)` returns bytes with **no automatic trailing LF**. It sorts object keys and uses the standard library's `ensure_ascii=True` string escaping. Compact spacing matches `json.dumps(..., separators=(",", ":"), sort_keys=True, ensure_ascii=True)`; pretty spacing matches `indent=2`. Decimal number tokens retain their original sign, precision, exponent spelling and exponent zeros.

The codec accepts normal JSON values and tuples. Object-key handling matches the standard encoder for strings, integers, booleans and `None`; incomparable mixed key types raise an error. Float values and float keys are rejected, including finite floats. A plain `Decimal` without an original token is also rejected. The codec does not manufacture a numeric spelling for an arithmetic result. `TokenDecimal` supports immutable `copy` and `deepcopy`.

As with Python's standard integer parser, integer `-0` becomes `0`. Decimal `-0.0` stays `-0.0`. JSON whitespace, key ordering and string-escape choices are standardized by the requested layout; arbitrary original formatting is not preserved.

## Actual acceptance

The frozen helper and verifier were published before execution in commit `bd513c45414b33e43729b672d6b1aa5361b17f37`. Actual execution completed with exit code **0**, terminal chunk `e0d231`, on Python 3.12.16.

- **184** complete-byte comparisons against standard `json.dumps` layouts cover compact/pretty, empty and nested containers, large integers, Unicode, control characters, surrogate escapes, key ordering and shared containers.
- **25** decimal tokens and **50** token-bearing layout comparisons cover negative zero, trailing precision, uppercase/lowercase exponents, signed and zero-padded exponents, long coefficients and very large/small finite exponents.
- **7** integer cases retain Python integer precision, including values above binary64 and 128-bit ranges and a 500-digit integer.
- **47** rejection controls cover duplicate keys, nonfinite constants, malformed tokens, floats, unbound Decimal values, unsupported values/keys, immutability and circular containers.
- Low-precision Decimal contexts do not round the parsed coefficient or token, and copy/deepcopy retain each token.

The original reference80 JSON was fully read and checked at **4,475,640 bytes / SHA256 065898df1d27315cc41a43cef56c399f979e7780637726f64b8619f5e9906283**. Its complete `parse -> encode(pretty=True) + LF` result is byte-identical. All **50,309** integer values and **24** decimal tokens remain exact.

The complete compact result is **2,408,867 bytes / SHA256 13de96c2b0a9175386021b5666b895230abc6aeefa0df36aaf109e54d73371bb**. Parsing that full compact result and encoding pretty plus LF also restores the entire original file.

## Complete artifacts

The actual report, all 96,262 bytes of individual acceptance results, the frozen request and the exact execution response are retained under `reports/exact_json_r155_v1`.

Both full JSON outputs are archived losslessly as gzip/base64 under `actual-v1/`; `output-archive.json` records their raw, gzip and transport identities. The archive worker independently decompresses and compares each whole output before reporting success. The pretty gzip is itself identical to the original published 126,228-byte numerical transport, SHA256 `d517727b1bafea6196ebd1499a507dcc4b20f738ad91dca3e02b55d1b62a12a0`.

These are pure JSON-data operations. The original reference file remained unchanged. No existing project reader, numerical reference, native program, Torch process or runtime observer was run. Consumer integration and its complete original predicates remain a separate step owned by the caller.
