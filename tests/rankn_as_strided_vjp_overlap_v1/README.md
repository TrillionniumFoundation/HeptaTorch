# Opcode 208 qualification

The suite has 2,334 literal input recipes: 1,730 positive-stride overlap cases,
128 conservative-hole cases, 448 raw-copy cases, eight previously deferred
opcode-207 geometries now admitted by opcode 208, and 20 remaining explicit
deferrals. The admitted total is 2,314. Two cases exercise every 16-bit incoming
word, covering 131,072 Half and BFloat16 words. The 16 boundary words for each
dtype are also tested as all 256 ordered pairs.

Inputs cover ranks 0 through 64, offsets, equal strides, unfolded windows,
multi-axis collisions, long reductions, singleton strides, empty inputs and
views, all four supported dtypes, and contiguous/gapped/Fortran/expanded incoming
gradients. `base_cases.py` is a byte-identical copy of the original opcode-207
input helper; its SHA-256 is
`1a9f68fd7e9b49ca9e9c6fe62c9d126b7271e75e87a2c4eac896b378e08aaf30`.

## Actual reference collection

`reference.py` runs real `AsStridedBackward0` with `torch.autograd.grad` in the
official pinned CPU Torch 2.15.0 environment, AVX2 and one thread. Expected
outputs are the actual result materialized with
`contiguous().clone(memory_format=torch.contiguous_format)`. It records complete
input and result bytes, metadata, reference input identity, and version checks.
It contains no HIA-derived numerical oracle.

For complete private installation custody, use:

```sh
python3 -I -S -B tests/rankn_as_strided_vjp_overlap_v1/collect.py \
  --prefix /absolute/private-reference \
  --copied-manifest /absolute/private-copy-manifest.json \
  --suite as_strided_vjp_overlap \
  --output /fresh/overlap208-reference-custody
```

The collector copies the producers, verifies the whole private installation
before and after, serializes access through the oracle lock, and retains process
receipts. `reference.py` by itself explicitly does not claim complete custody.

## Native gate

```sh
python3 -I -B tests/rankn_as_strided_vjp_overlap_v1/qualify.py \
  --binary /absolute/native/heptatorch \
  --build-report /absolute/native/build.json \
  --reference /absolute/overlap208-reference-custody/as_strided_vjp_overlap \
  --output /fresh/overlap208-native
```

This gate imports no Torch. It requires every literal input and the full actual
reference population, verifies the native ELF and compiled HIA source against
the build report and current modules, then compares all result bytes and
metadata. The pinned physical observer checks actual ownership, Storage and
Version independence, input immutability, releases and stale handles. Additional
controls cover malformed messages, invalid handles, dtype/shape/Storage
mismatches, strict AD leaf refusal, input aliasing, independent output mutation,
output survival after input release, and complete Owner rollback on late errors.
The eight newly supported geometries are also sent to unchanged opcode 207 and
must still fail there.

Request/response frames and process receipts are retained. Complete Owner bytes
are compared during execution; the report does not claim offline replay of raw
Owner archives. Run memory-heavy full native gates serially when the executor
has limited RAM; test assertions and populations must not be reduced to fit.

## Recovery provenance and current qualification status

On 2026-12-14 the executor was reset during simultaneous long native gates. Its
`/home` and `/tmp` filesystems disappeared, including the original uncommitted
opcode-208 files, native builds, collected references, raw frames, and failure
receipts. This directory and its HIA package were reconstructed from the durable
opcode-207 baseline and the surviving implementation notes, then placed in the
repository for an immediate source checkpoint.

The earlier code had exposed and corrected two actual Half NaN differences:
payload canonicalization after scalar multiplication/conversion, and the sign
chosen when both accumulator and incoming value were NaNs. Both corrections are
present in this reconstruction. The pre-reset full reference collection had
completed; the final full native gate had not completed. None of those lost
artifacts qualifies this recovered source, which has new file identities.

Fresh cold build, fresh actual reference collection, and full native execution
are required. A source checkpoint or a historical hash is not a runtime PASS.
There is no full-PyTorch completion claim and the original differentiable-fill
AD/history cases remain open.
