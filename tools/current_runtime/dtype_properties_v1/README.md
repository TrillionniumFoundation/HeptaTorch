# Pure HIA public dtype properties and conversions

This package appends one scalar export to the complete fixed 18-function,
seven-export dtype-native-domain source. All eighteen original function bodies
and all seven original signatures remain byte-identical. The result has 25
functions and eight exports. The new entry implements the fixed public dtype
properties and conversions in ordinary HIA integer/control-flow code.

This delivery is source-only. No Python source gate, HIA compilation, foreign
ABI call or actual PyTorch property observation has been executed by its author.
Native runtime qualification, Python dtype-object implementation and public
acceptance remain **HOLD**. An older entry's qualification does not qualify this
new export.

## Exact ABI

Include `heptatorch_dtype_properties.h`. It retains the complete original native,
argument and public dtype header chain. Keep the corresponding existing header
directories on the C/C++ include path.

~~~c
uint64_t heptatorch_dtype_property(
    uint64_t operation, uint64_t dtype, uint64_t index);
~~~

The result is `(status << 32) | value`. Errors have a zero low word. Dtype values
are public c10 `ScalarType` identifiers, not Tensor transport dtype tags. The
entry admits exactly 0 through 46. `Undefined=47`, `NumOptions=48` and every
larger unsigned value are rejected.

| Operation | Meaning | Index | Success low word |
| --- | --- | --- | --- |
| 0 | `is_floating_point` | 0 | 0 or 1 |
| 1 | `is_complex` | 0 | 0 or 1 |
| 2 | `is_signed` | 0 | 0 or 1 |
| 3 | `itemsize` | 0 | Storage bytes |
| 4 | `to_real()` | 0 | Public dtype identifier |
| 5 | `to_complex()` | 0 | Public dtype identifier |
| 6 | Abbreviation length | 0 | 1 through 10 |
| 7 | Abbreviation byte | Less than its length | One ASCII byte |

| Status | Meaning |
| --- | --- |
| 0 | Success |
| 1 | Invalid public dtype identifier |
| 2 | Signedness unsupported for a quantized dtype |
| 3 | Signedness undefined for a bits dtype |
| 4 | Conversion to complex unsupported |
| 5 | Invalid operation |
| 6 | Invalid index |

Validation is ordered: operation, public dtype bound, index, then the property
decision. An invalid operation wins even when the dtype is also invalid.
Operations 0 through 6 require index zero. Operation 7 checks the complete
length before subtraction, multiplication, word selection or shifting.
Abbreviation bytes exclude a terminating NUL.

The implementation allocates no memory, imports no external functions and reads
or writes no Owner state.

## Fixed upstream meaning

The complete primary inputs are pinned at PyTorch source commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` and separately at official-wheel Git
commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. All 23 selected whole files
are equal across those different commits. Actual wheel behavior still requires
the independent reference run.

Public bindings:
[torch/csrc/Dtype.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/csrc/Dtype.cpp).
Category and conversion decisions:
[c10/core/ScalarType.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.h)
and
[torch/headeronly/core/ScalarType.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/core/ScalarType.h).
Complete abbreviation switch and fallback names:
[c10/core/ScalarType.cpp](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/c10/core/ScalarType.cpp).
The source contract records all 47 rows, every source identity and the complete
parent program.

Several distinctions are explicit:

- `is_signed` reports status 2 for identifiers 12, 13, 14, 16 and 17; status 3
  for identifiers 18 through 22.
- All four complex types are signed. This follows the complete
  `numeric_limits<c10::complex<T>>` inheritance in
  [complex_utils.h](https://github.com/pytorch/pytorch/blob/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457/torch/headeronly/util/complex_utils.h)
  and the complete real component traits.
- `Float8_e8m0fnu` (44) is floating and unsigned.
- The empty `UInt1` through `UInt7` and `Int1` through `Int7` C++ storage structs
  each occupy one byte. Packed `Float4_e2m1fn_x2` also occupies one byte.
  Itemsize follows `scalarTypeToTypeMeta(...).itemsize()` through the complete
  `ScalarTypeToTypeMeta.h`, `typeid.h` and `typeid.cpp` on Linux x86_64.
- `to_real` maps 8 to 5, 9 to 6, 10 to 7 and 46 to 15; every other public dtype
  is unchanged.
- `to_complex` maps 5 to 8, 6 to 9, 7 to 10 and 15 to 46. Existing complex types
  remain unchanged. Every other public type reports status 4.
- The 47 complete abbreviations contain 221 ASCII bytes, with maximum length
  ten. A private one-result selector supplies low64, high64 or length, preserving
  compatibility with the existing scalar source parser.

## Complete construction and proof

`properties.hepta` contains the seven added bodies. `exports.hepta` contains
the entire original program with the new export and appended bodies.
`source-contract.json` includes every complete function identity, the entire
original source and both whole-program edits. The constructor replays forward
construction, recorded-position inverse and global literal inverse.

The model checks every parsed instruction, SSA value, call signature,
control-flow edge and body. It compares 329 scalar requests, all 221 abbreviation
bytes and 14,326 boundary/partition requests. These source-model controls are
never presented as actual Torch observations. All 36 new blocks and 30 new
edges are reached. Every checked shift remains in 0 through 63 after explicit
input bounds.

The complete source has 115 blocks, 1,310 instructions, 41 calls and 101 edges.
Maximum parameter count is 7, maximum SSA index is 386 and maximum blocks per
function is 22. Original compiler bounds of 16 parameters, 2,047 SSA indices and
256 blocks per function remain unchanged.

Four source controls alter the public upper bound, unsigned Float8 signedness,
the last abbreviation length and byte-shift arithmetic. The JavaScript model
rejected all four with concrete witnesses. `proof.py` contains the corresponding
full Python model and controls for the future source gate.

Run from the repository root with all complete pinned parent inputs present:

~~~sh
python3.12 -I -S -B tests/dtype_properties_v1/check.py \
  --output "$RUNNER_TEMP/hia-dtype-properties/evidence/source-preflight.json"

python3.12 -I -S -B tools/current_runtime/dtype_properties_v1/compose.py \
  --output "$RUNNER_TEMP/hia-dtype-properties/source"
~~~

The constructor writes entire `aggregate.hepta` and `source-admission.json`
files and reads both back. The checker also validates complete reference
sources, their whole Python inverses and the actual-writer argument interface.
It imports no Torch and starts no child.

`tests/dtype_properties_v1/README.md` specifies the independent 47-by-seven
reference route, complete exception retention and private custody. Actual
native comparison is a later qualification stage and must use that fresh
reference together with separate raw ABI controls.
