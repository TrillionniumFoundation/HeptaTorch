# RMSprop public F32 parameters with F32/F64 scalar step state

This package qualifies the 3,542-function production image for the finite CPU
public RMSprop cases below. All 31 cases passed the fixed PyTorch comparison
with zero differences, and every native request/response frame was independently
decoded. The earlier 29 cases and their complete observed tensor fields and
values are unchanged.

## Actual result and scope

| Measure | Actual result |
| --- | ---: |
| Cases | 31 |
| Update cycles | 154 |
| Complete tensor snapshots | 1,740 |
| Metadata fields compared | 19,140 |
| F32 words compared exactly | 5,488 |
| F64 scalar words compared exactly | 16 |
| Complete public request/response frames | 7,691 |
| Differences | 0 |
| Earlier cases checked against both previous original reports | 29 |
| Earlier snapshots / F32 words | 1,521 / 5,076 |
| Earlier observation differences | 0 |

Each snapshot has all twelve fields: dtype, element size, shape, strides, number
of elements, storage bytes, storage offset, version, requires-grad, leaf status,
retains-grad, and the complete logical bytes. Numeric comparison has zero
tolerance. The comparator does not calculate an RMSprop expected value.

The added cases retain the original mathematical F64-step case and exercise
F32 to F64 and F64 to F32 setting changes during one ordinary optimizer session.
The latter initializes three parameters' scalar states under different settings;
their final step dtypes are F32, F64, and F32. Existing state keeps its own dtype
after subsequent setting changes. All parameters, gradients, and moment tensors
in this qualification are explicitly F32.

The new ambient setting is deliberately limited: only RMSprop's lazy scalar
`step` allocation consumes it. Other factories and optimizers were not extended.
This is not complete `torch.set_default_dtype` coverage. Public commands 60080
and 60081 set and read dtype codes 0 (F32) and 4 (F64). Tensor values remain
explicitly typed. F64 parameter/moment arithmetic is outside this package's
qualification.

The inherited cases cover ordinary creation, option inheritance and parameter
groups, all four independent state-slot pairs, lazy state for absent gradients,
defined zero gradients, centered and momentum choices, weight decay, maximize,
gradient reuse, zero-grad modes, state publication, and normal object release.
They use finite CPU inputs with `foreach=False`, `capturable=False`, and
`differentiable=False`. No claim is made for the whole PyTorch API, every native
operation, or an untested execution path.

## Source and full production build

| Artifact | Bytes | SHA256 |
| --- | ---: | --- |
| Full 3,542-function source | 11,479,796 | `e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d` |
| Executed production image | 12,963,840 | `266cb8e34ee4a0c676731d37447022e346daf30238bed7c68ca4d582cf1ae881` |
| Frozen 31-case plan | 47,141 | `8a0324861d37e26d5593ebb090596cfe46219f796ef3cf650ee89deee3f82647` |
| Independent comparator | 32,640 | `bf8572e29fed134428bca750d5f170612cd4c453efed1ffab38677a3dec9c23b` |
| Complete comparison report | 106,419 | `c0a164e7698cd0fedbd67b9b165a3a8c8f3249fdeb142f31ba991b9323c016a6` |

The source extension was published as unreferenced commit
`456b1e84baa8c55f4f9e7a6bc955e84c9a09cafe` and integrated in
`322b0da0a74789672a54a81800d14b1645fa054c`. Its complete source manifest is
`reports/owned_rmsprop_default3542_v1/source-bundle-manifest.json`. All 3,532
parent functions are recoverable by the recorded whole-source inverse; the
sixteen original F32 mathematical helpers are unchanged.

This image was independently built twice from the entire production source.
Both builds completed all 31 units and 32 supervised processes. All 100 complete
products, including file modes, were identical. The complete build records and
39 resource samples are under this package's `build/` report directory. The
original source, compiler, linker, supervisor, resource predicates, 1,200-second
phase limit, 16 MiB image limit, 64-object limit, 8,192-instruction limit,
256-function-per-unit limit, and 8 MiB stack limit were retained.

The source/build qualification and the finite public qualification are recorded
separately. Neither the earlier 89-function mathematical fixture nor the earlier
3,532-function image is used to confer qualification on this image.

## Fixed reference and independent replay

The actual reference is PyTorch `2.15.0+cpu`, wheel build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The separately recorded inventory
commit is `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`; these identities are not
interchanged. The reference interpreter is located through the fixed package's
original pins and private prefix, under the unchanged original strict-oracle
lock. Both complete installation-custody records are 12,636,109 bytes with
SHA256 `0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92`.

The reference producer executes PyTorch and does not import HIA. The native
producer executes the full new image through normal stdin/stdout public
requests, and does not execute Torch or calculate reference updates. The
comparator reads their saved files independently. It verifies complete
transcripts, public tensor metadata and bytes, all state-slot pairs and masks,
group memberships, exact F64 option words, input literals, mutation order,
default-dtype getter/setter results, and normal releases. It then compares all
reference/native fields and the first 29 cases with both earlier original
reports. Every producer and comparator retains a complete inverse to its
earlier qualified source.

The complete original reference and native reports have identities:

| Report | Bytes | SHA256 |
| --- | ---: | --- |
| Fixed reference | 1,096,197 | `a888c3035b5c1bd074328acb36e34c13ecb1baa8f0a145e7f7fa8c1b6b361695` |
| Native observations | 1,137,728 | `bff764686df359e9c261ad025aff32ef36c7d577eee37760695a199c63962d69` |

The portable ZIP retains 332 complete original files, including every wire
transcript and the two earlier 29-case reports used for regression. Its 571,049
bytes have SHA256 `6ac1ebb476fa1d590a23855c38f9cba37fbb56bae5ef5ec0a80625d5a9cb0237`.
The ordered base64 parts and all member identities are in
`portable-observations/manifest.json`. Larger native products, full source, and
both complete installation-custody records remain on the retained host with
whole identities in `retained-artifacts.json`.

To recover and replay saved observations without launching Torch or HIA:

```sh
python3 -I -S -B tests/owned_rmsprop_default3542_public_v1/recover_evidence.py \
  --repository /absolute/path/to/repository \
  --output /absolute/path/to/fresh-replay-directory
```

That replay was actually run after transferring the complete package and passed
all 31 cases, all 7,691 frames, and the unchanged earlier 29 cases. Its report is
`portable-replay-report.json`. It verifies saved evidence; it does not claim a
new native run or revalidate a currently running remote image.

## Durable process records

| Work | Durable job | Actual terminal |
| --- | --- | --- |
| Full paired build | `1a28970e369-774e-583e` | 0, complete streams |
| Native public observation | `1a2897ba253-774e-58b6` | 0, 4,340 stdout bytes, 0 stderr bytes |
| Fixed reference observation | `1a2897c14ab-774e-58bb` | 0, 3,640 stdout bytes, 0 stderr bytes |
| Supervised strict comparison | `1a2897f3c4f-774e-58d9` | 0, 432 stdout bytes, 0 stderr bytes |

The original reference launch `1a289797d0e-774e-58a7` had an inconclusive
transport response. Its historical execution outcome remains unknown. The
official same-identity retirement operation subsequently confirmed the original
launch was fenced against future execution; the immutable 820-byte fence is
retained under `durable/reference-original-fenced/launch.json`. Its SHA256 is
`8205436aed9e858c8d51e51a5487541fcbf843a0cabf5257eab44e57e1f04393`.
The successful reference run has a separate identity and fresh source/output
paths. No success, failure, or historical non-execution is inferred for the
original unknown launch.

All work in this qualification used source-level checks, finite arithmetic,
normal public API calls, and ordinary retained files. It did not use process
memory inspection or machine-code analysis.
