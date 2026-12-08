# Native Half logarithm over the complete898 runtime

This extension adds command3 / unary operation13 for F16 and BF16 tensors.
The complete898-function source is reconstructed from fixed858 with the pinned
native-view integration. The candidate contains901 HIA functions in17 native
objects: the original public unary dispatcher is retained under
`half_log_previous_unary`, and the new dispatcher selects only Half log.
The other897 predecessor bodies remain byte-identical. Complete source reversal
recovers every byte of the fixed898 source.

HIA performs shape/layout iteration, allocation, logarithm arithmetic, conversion,
and stores. Rank0–4 direct strided views, overlap, zero strides, empty tensors,
and input storage offsets follow the existing native view and allocator limits.
Outputs retain the input dtype and own fresh Storage and Version objects.
Requires-grad Half input remains unsupported; this extension does not implement
Half reverse-mode AD.

The value kernel handles signed zero, infinity and the negative domain explicitly.
Both signs of zero produce negative infinity. Positive infinity remains positive
infinity. Negative nonzero values, including negative infinity, produce quiet
NaN. These are tensor numerical results, not Python domain exceptions. Both input NaNs and negative-domain results use the locked AVX2 log canonical
NaN: positive0x7e00 for F16 and0xffff for BF16. This operation-specific rule
differs from the payload behavior of other Half unary operators. Positive finite values use the
existing native F32 logarithm and native narrowing. Strict execution must
verify every resulting bit against the locked Torch CPU oracle; the source
algorithm alone does not establish backend compatibility.

## Required qualification

`ci.py` builds the actual898 predecessor, builds the901 candidate twice from
fresh partitions, then runs the independent observer. Both candidate sources,
all17 objects and final ELF must match. The original72 direct-view requests
must actually refuse operation13 on the898 executable with status7 and
unchanged ownership before their successful new behavior is qualified.

The matrix contains844 cases and968,310 elements, including all65,536 encodings
of each Half dtype through contiguous-vector, gapped-scalar, and actual
31-element row-tail layouts. The census checks every observed input encoding
exactly once per dtype and path. Shape, stride, physical/logical bytes, raw
storage, independent output lifetime, shared input Version, failed transaction
rollback and stale-handle rejection remain required. Two actual allocation
failures must recover the identical request after restoring the memory limit.
Two mutation controls, two budget refusals, two other-dtype fallback controls,
seven complete terminal transports and all eleven oracle provenance checks
are mandatory.

An independent160-digit Decimal logarithm selects16 inputs closest to output
rounding midpoints for each dtype without consulting Torch. Twenty explicit
domain/boundary values are tested on zero, unit and gapped strides. The observer
also checks every input/output against this real-valued reference and its
singularity/NaN classification. Torch may differ from directly rounded real log
by at most one target word owing to its intermediate F32 path; this allowance
does not apply to the native comparison, which remains byte-for-byte exact.

Run against the fixed toolchain and locked oracle:

```sh
python3 -I -S -B tools/current_runtime/half_log/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-half-log-output
```

Source rejection controls, build-only results and partial numerical results do
not qualify this extension. The original27 integration observers are not rerun
by this component command. Its final receipt explicitly reports that limit;
qualification of a combined successor requires its own full integration run.
`canonical_credit` and `full_pytorch_rewrite_complete` remain false.
