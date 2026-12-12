# Standalone HIA rank-N index views

This candidate implements `select.int`, `narrow` and `slice.Tensor` through
opcode 160. Operation bodies are explicit HIA. Python composes/checks source,
invokes the pinned native tools, collects evidence and replays archives; the
executing tensor operations have no Python or PyTorch fallback.

## Exact identity

| Item | Value |
| --- | --- |
| Functions / cold compilation units | 1,488 / 28 |
| Complete source bytes | 4,784,945 |
| Source SHA-256 | `0da2dedb3287db273dad5694a7856c000f8541026495960e2be2208201139048` |
| Native bytes | 6,160,384 |
| Native SHA-256 | `2ffc5ebe4890d3ceffc58ee6781f38260ad221ce56859bfa767c711c0a3b9cc4` |
| Manifest SHA-256 | `8a858683b83f46ab02734dac71f3bfa0a0d927ddaddfd12268537286b95dcfb1` |
| Parent source SHA-256 | `6ca6dac2d4faf1a5c9728aff19d7f3158f5368608dad188be9014e1b146491ac` |

The composer verifies a complete inverse to all parent bytes, one changed outer
dispatcher, eleven added functions and 1,476 unchanged parent bodies. The
profile remains standalone. Its `runtime_qualified: false` field is a build-only
declaration; finite runtime qualification is recorded separately.

## Build

Run from the repository root with fresh output paths:

```bash
python -I -S -B tools/current_runtime/rankn_index_views_v1/build.py \
  --check-only --output /absolute/new-source-check
python -I -S -B tools/current_runtime/rankn_index_views_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session --output /absolute/new-cold-build
```

Both tools are SHA-pinned. Every unit is compiled without object reuse. The
strict reader binds every compiler input/output, process completion, complete
stderr stream, exact linker request and resulting ELF. [PROTOCOL.md](PROTOCOL.md)
describes the request format, finite domain, ownership and refusals.

## Validation status

The actual pinned CPU PyTorch reference contains 1,732 input recipes and
180,510 calls: 51,378 selects, 61,800 narrows and 67,332 slices. Its complete
archive reader verifies original sources, process streams, loaded wheel members,
inputs, logical/physical bytes, real base identities and exception records.

The upstream process reported 98,807 successes and 81,703 exceptions. Of those
successes, 98,759 have admissible geometry; 48 contain negative dimensions.
Those 48 observations remain explicit differences and must be refused by the
native implementation with the complete Owner unchanged. They do not support
an exact full-matrix PyTorch compatibility claim.

| Gate | Current evidence |
| --- | --- |
| Complete source inverse | Passed |
| Full cold build and strict image binding | Passed locally and in durable execution |
| Actual reference archive admission | Passed with all 48 anomalies retained |
| Full native matrix and independent replay | Running; no complete qualification claimed yet |
| Old-kernel interoperability after public-root release | Passed: 36 groups, 108 new index views, 330 old-kernel outputs, 217 frames, 252 complete Owner observations |
| Dedicated protocol and actual memory-pressure controls | Pending |

The literal interoperability gate chains transpose, offset-changing narrow,
positive-step slice and rank-reducing select. Old kernels consume the surviving
view after public-root and intermediate-view release. Fresh outputs survive
source reclamation and are finally reclaimed. Independent pure replay verifies
all original traffic, complete Owners and late-failure rollback records.

Earlier development smoke/build evidence is retained separately and does not
qualify this changed image. Full PyTorch API coverage, autograd, device kernels,
export and distributed execution remain unqualified. The complete rewrite is
unfinished.
