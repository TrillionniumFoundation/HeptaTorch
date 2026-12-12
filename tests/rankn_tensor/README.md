# Rank-N Tensor native and PyTorch qualification

The recorded run passed **1,656 actual native cases** against an independent
process running official PyTorch 2.15.0+cpu, git
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The native process does not import
Torch or interpret HIA. The physical observer independently reads its own
native child's Owner bytes without modifying them.

Every rank 0–64 and every public dtype is exercised. The ABI is:

| Code | Dtype | Bytes |
| --- | --- | ---: |
| 0 | float32 | 4 |
| 1 | bool | 1 |
| 2 | int64 | 8 |
| 4 | float64 | 8 |
| 5 | float16 | 2 |
| 6 | bfloat16 | 2 |

Four layouts cover dense geometry, holes/nonzero offsets, permuted axes and
zero-stride overlap. Another 96 cases cover empty shapes and singleton axes
with maximum signed-64-bit strides. Inputs include signed zero, subnormals,
infinities, NaN encodings and integer extremes; comparison preserves raw bits.

All protocol-147 actions are exercised: create, query, logical read, fresh
contiguous copy, release and detached alias. Tests check source bytes, logical
results, complete metadata, independent copy Storage/Version, shared alias
Storage/Version, independent geometry, source-first release, surviving aliases,
stale handles and geometry reclamation. Invalid domain/payload controls,
private geometry-hold refusal, legacy rank guards, request-local handles and
late-frame failure after allocation require byte-exact transaction rollback.
Read-only requests preserve every Owner byte; normal commit can relocate it.

| Actual gate | Result |
| --- | --- |
| Independent Torch | 1,656 cases; exit 0; empty stderr |
| Native matrix | 1,656 cases; 25,019 frames; 35,123 Owner observations |
| Matrix rollback comparisons | 1,276,417,824 bytes |
| Matrix read-only comparisons | 8,104,484,256 bytes |
| Real 56 MiB RLIMIT_AS resource gate | 408 frames; 417 Owner observations; two OOM refusals; 130 stale handles |
| Resource rollback comparisons | 2,251,647,552 bytes |

The resource gate reaches 65 live rank-64 Tensors and a 16 MiB arena in each
phase. OOM preserves the Owner and live aliases. Non-LIFO release recovers the
same capacity without arena growth; slot generations never resurrect handles.

The current controller samples and verifies the child's actual address-space
limit after its first native response, eliminating the fork/pre-exec observation
window. The [separate repeated resource gate](../../evidence/rankn-resource-limit-observation-20261212/README.md)
passed the same 408 frames and 417 Owner observations. The original archived
limit receipt already showed the correct 56 MiB value and remains preserved.

Source: `085c515adebe208413a331fff5a2324ecfaed8253391acdfa0228a8f0ea6d16e`.
Executed ELF: `5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260`.
Raw Torch records: `f52af437d26950c8a533681b5bd07e3c29d378106bfa018c3585c16431947004`.

The required cold-build receipt binds the aggregate, manifest, all 26 actual
source/object pairs, fixed compiler/linker, 27 process receipts, link request
and executed ELF. Reference binding checks current recipes/oracle source, raw
records, actual process streams/receipt and provenance. This controller used
the first cold build; a separate second cold build belongs to the integrating
agent's evidence.

## Reproduce

Build with [the complete candidate instructions](../../tools/current_runtime/rankn_tensor_v1/README.md).
Use Linux x86-64 CPython 3.12 with the exact pinned Torch for the oracle:

```sh
python3.12 -I -S -B tests/rankn_tensor/collect_reference.py \
  --python /absolute/pinned-torch/bin/python --output /absolute/new-reference
python3.12 -I -S -B tests/rankn_tensor/qualify.py \
  --repository "$PWD" --binary /absolute/native/heptatorch \
  --build-report /absolute/native/build.json \
  --reference /absolute/new-reference --output /absolute/new-qualification
python3.12 -I -S -B tests/rankn_tensor/resources.py \
  --repository "$PWD" --binary /absolute/native/heptatorch \
  --build-report /absolute/native/build.json \
  --reference /absolute/new-reference --output /absolute/new-resources
```

Output directories must be new. Copy a remote oracle's complete directory, or
restore the archived `reference` directory. Diagnostic `--case-limit` runs are
marked partial. Assertions must stay enabled. Evidence includes all actual
oracle records, wire streams, compressed Owner snapshots and per-frame checks.
The manifest binds archive bytes and every member. `restore_evidence.py`
verifies ordered parts before restoring into a new directory.

## Preserved development observations and scope

The initial fixture confused dtype codes 4–6; the initial observer omitted
Storage's implicit weak reference. Both test-side assumptions were corrected
against the existing ABI before the full run. No HIA behavior or expected Torch
answer was weakened. The first resource setup mistook initial 64 slots for
fixed capacity; the final gate observes normal growth to 256 slots.

A separate 24 MiB run is preserved: after OOM, later metadata requests also
returned status 3 because another transactional Owner clone did not fit. The
56 MiB result does not establish recovery under arbitrary memory limits.

This gate covers bounded no-gradient CPU strided geometry and ownership. It
does not qualify general rank-N arithmetic, reductions, autograd, accelerators,
channels_last_3d, unbounded shapes or complete PyTorch coverage. Separate legacy
coexistence and source-scope gates remain necessary. Full rewrite stays false.
