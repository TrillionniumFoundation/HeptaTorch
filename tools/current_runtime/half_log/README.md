# Native Half logarithm

Command `3`, operation `13`, now implements `log` for no-gradient F16 and BF16
tensors in HIA. The native dispatcher selects this route only for these two
dtypes and this operation; every other request retains its original route.
The allocator, tensor traversal, logarithm, narrowing, layout selection and
Storage/Version ownership all execute in the compiled native application.
Python and Torch are build and independent qualification tools.

The kernel accepts the existing rank-zero through rank-four direct strided
tensor profile: positive offsets, gaps, transposes, overlapping views, zero
strides, singleton dimensions, dense axis permutations and admitted empty
aliases. It reads through `tget`, writes through `taddr`, and produces an
independent output with the fixed Torch reference's shape and strides. The
existing shared constructor's dimension limit remains 262,144; the identical
over-limit requests remain errors. This extension does not add Half autograd.

## Native arithmetic and exceptional values

`native_half_log_word` widens the input to F32, calls the existing integer
floating-point `logf` implementation, then narrows to the original Half dtype.
The original primitive and all declared dependencies are fixed by the source
contract. No lookup table of Torch logarithm answers is included in the HIA
application.

The exceptional output policy is the actual policy of the locked Torch
2.15.0+cpu AVX2 reference:

| Input | F16 output | BF16 output |
| --- | --- | --- |
| Either signed zero | Negative infinity, `0xfc00` | Negative infinity, `0xff80` |
| Positive one | Positive zero | Positive zero |
| Positive infinity | Positive infinity | Positive infinity |
| Negative nonzero value, negative infinity, or any NaN | Positive canonical NaN, `0x7e00` | Canonical NaN, `0xffff` |

This policy differs from the existing sqrt and exp kernels. Input NaN sign and
payload are intentionally not retained by this logarithm profile.

## Complete standalone execution

The standalone extension over fixed858 and the direct-view prerequisites has
**864 HIA functions and 16 objects**. Two fresh builds produced identical source,
all sixteen identical objects and an identical linked executable. The full run
passed all eleven existing oracle-provenance checks and **976 numerical cases,
972,666 output elements and 20,145 request/response frames**, with zero native
versus Torch differences in both physical and logical output order.

| Dtype | Cases | Output elements | Independent real-domain comparisons |
| --- | ---: | ---: | ---: |
| F16 | 488 | 488,125 | 371,110 |
| BF16 | 488 | 484,541 | 373,798 |
| Total | **976** | **972,666** | **744,908** |

Every one of the 65,536 input encodings of each dtype is observed exactly once
in each of three complete census paths: contiguous inputs, stride-two inputs,
and 31-element row tails with a row gap. The reference's vector and scalar
routes are exercised by these geometries; this is not a claim that the HIA
implementation itself uses SIMD instructions. Additional cases cover all
rank-four axis permutations, vector boundaries, mathematical rounding
midpoints, domain boundaries, zero-stride broadcasts and admitted resource
limits.

The same run preserves the actual original predecessor executable and all 72
of its original log refusals. It also checks two shared-version mutation and
rollback controls, two actual allocation failures followed by identical-request
recovery after restoring `RLIMIT_AS`, two constructor-budget refusals and two
non-Half fallback routes. The seven native sessions require successful terminal
process exits and complete input/output streams.

The draft driver had copied exp's denominators of 871 cases, 969,201 elements,
and at least 900,000 mathematical comparisons. Those cannot describe logarithm:
negative nonzero inputs and NaNs are outside its real domain. The driver now
requires the exact dtype-specific input census shown above, calculated before
the native run. All such exceptional inputs still require exact Torch/native
word comparisons; none were removed or assigned a wider compatibility tolerance.

## Mathematical reference is reported separately

The observer independently computes logarithms with a 100-digit Decimal
reference and exact Half-format round-to-nearest-even conversion. Native output
must separately match the locked Torch output byte for byte. The mathematical
comparison records one finite input whose Torch result differs from correctly
rounded real logarithm:

| Dtype | Input word | Torch and native | Correctly rounded real log |
| --- | --- | --- | --- |
| F16 | `0x1d78` | `0xc53c` | `0xc53b` |

This input appears 294 times in the full layout and midpoint corpus. Every
occurrence is retained in the report. There are no BF16 mathematical differences
in this corpus. The component qualifies the stated fixed Torch profile; it does
not claim mathematical correct rounding for every Half logarithm.

## Independent physical readback and evidence

An independent reader consumed all four capture streams, all 4,062 captured
frames and all 20,145 request/response pairs. It reconstructed all 976 case
inputs, matched all 976 logical outputs to actual native opcode-98 responses,
compared all 972,666 logical and physical output words, and checked metadata,
aliases, independent output Storage/Version and output lifetime after input
release. It also rechecked the mathematical corpus, all three build manifests,
51 compilation/link receipts and the eight driver process receipts.

Complete Owner memory comparisons were performed by the live observer, but
those full memory snapshots were not saved. The pure reader therefore cannot
repeat full-Owner byte-equality assertions offline. Its recorded scope states
this limit and does not claim another Torch execution or additional installation
provenance.

The [published execution receipt](execution.json) binds the source, executable,
complete run, independent reader and [multipart archive](evidence/qualified-20261207-4686/manifest.json).
The archive retains both cold builds, the actual predecessor, all observer and
wire streams, the exact executed source and fixed build inputs. Every archive
member is independently read back with its full byte hash, size and mode.

| Identity | SHA256 |
| --- | --- |
| Standalone complete HIA source | `f9288e891da6d03d403e909df6a61fe717ed57de98d5bdb0c189063f38f439b8` |
| Standalone ELF | `8ccfa95e15dd1d9e0c12fb22d9ddf599d8bc0867189789575ec8c7c84c28c79d` |

## Reproduce

Prepare the repository's fixed858 toolchain and the locked CPU Torch reference,
including the original installation report, then run:

```sh
python3 -I -S -B tools/current_runtime/half_log/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/locked-oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /new/absolute/half-log-run
```

`apply_extension(parent)` supports a composed runtime when all frozen native
dependencies match. Its complete inverse must recover every parent byte. The
77 source rejection controls cover the standalone projection. A shared image
must perform its own complete inherited suites and this full log matrix; the
standalone result is not transferred to another executable. This component
does not change full-declaration, derivative, canonical-runtime or system
acceptance counts. The entire PyTorch rewrite remains unfinished.
