# Native F16 and BF16 tanh over direct views

`tanh.hepta` implements unary operation 15 for no-grad F16/BF16 tensors. The
HIA kernel reads actual input strides, widens each finite word to F32,
evaluates the native `tanhf`, and narrows to the input dtype. It explicitly
returns `0xffff` for every NaN of either dtype, matching the locked oracle's
observed scalar and vector policies. Signed zeros remain signed zeros and
infinities map to the corresponding signed one. No Python, Torch, or host
math call executes the native operation.

This is a **scoped pass** against the locked Torch 2.15.0 CPU wheel with AVX2
selected. It does not establish complete PyTorch compatibility or close the
repository-wide rewrite contracts.

## Scope and complete execution

The route supports rank-zero through rank-four direct aliases, including
offsets, dense permutations, transposes, gaps, overlapping storage, zero
strides, singleton dimensions, and empty views. Tagged `INT64_MAX` empty
offsets are included. The shared descriptor retains its 262,144-element
per-dimension and 16,777,216-element nonempty-product bounds; the operation
introduces no additional element cap.

| Observation | Result |
| --- | ---: |
| Numerical/layout cases | 1,120 |
| Output elements | 977,418 |
| Native versus Torch byte differences | 0 |
| Independent Decimal reference checks | 955,276 |
| Mathematical reference differences | 0 |
| Actual protocol frames | 22,593 |
| Complete 65,536-word input censuses | 6 |
| Original predecessor refusals | 72 |
| Mutation and rollback controls | 2 |
| Actual OOM and identical-request recoveries | 2 |
| Shared dimension refusal/rollback controls | 2 |
| Retained non-Half dispatch controls | 2 |
| Clean transport sessions | 7 |
| Source rejection controls | 85 |
| Oracle provenance checks | 11 |

The six actual-input censuses cover every 16-bit word of each dtype on three
paths: contiguous vectors, gapped scalars, and noncoalescible rows of 31
contiguous elements. Every encoding appears exactly once per census. The complete fresh gate has zero Torch differences.

Additional cases cover all rank-four axis permutations with dense and gapped
strides, all NaNs, vector-boundary lengths, broadcasts, empty views, and a
262,144-element dimension. Independent 100-digit Decimal calculations select
the 16 inputs closest to output rounding midpoints for each dtype; each
repeats at lengths 1, 31, 32, and 33 and strides 0, 1, and 2. Boundary fixtures
include neighbors of zero, one, normal/subnormal boundaries, infinities,
NaNs, saturation to one, and the native arithmetic's 0.5 and 10 branch points.

The observer checks physical and logical bytes, dtype, shape, output strides,
fresh storage/version identities, unchanged inputs, view survival after root
release, output survival after all input releases, stale handles, and full
transaction rollback. Actual OOM controls lower the native process's address
space limit, require an unchanged owner on failure, restore the limit, and
successfully replay the identical serialized request.

## Source and build identity

`project.predecessor(fixed858)` reconstructs the 861-function native predecessor
with direct Half constructors. `apply_extension(parent)` binds 41 native
dependencies, saves the previous unary dispatcher, and adds three functions.
All other bodies remain byte-identical, and an exact whole-source inverse
recovers the input. The standalone candidate contains 864 functions. Two
separate cold builds produce identical sets of 16 objects and the same ELF.

| Object | SHA-256 |
| --- | --- |
| Fixed858 source | `6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd` |
| Actual predecessor source | `9eb22be0b23ccd48b3c98a66982232111a5c2384182f870951b8fb1acd98f0ae` |
| Actual predecessor ELF | `980656ffd27645742f662266c263b43fc619a0b5b5bfeb1d674fd11480903d1a` |
| Candidate source | `efecdb891404384883524266f7fcc025c25437595153b9624c23fd965c3548df` |
| Candidate ELF | `83f96272e18352313b0a2ea7c67e1359be55890bce382e756d3398f0c0073471` |

The observer exposes `run(args, source_admission=None)` for composition with
other source-bound native extensions. An integration caller supplies complete
source admission and the actual predecessor through `--predecessor-build`;
all numerical, lifetime, and resource requests remain mandatory.

## Retained evidence

`execution.json` binds the freshly completed CI run and its qualifier report.
The complete raw run is retained in
`evidence/revalidation-20261206/manifest.json`: 318 files, 120,503,846 expanded
bytes, split into three archive parts. Its SHA-256 is
`0a54d61a7cc38a715ff9c04d3249c2d83b9bd6bb6505fea79b9834d1bb825d1e`.
It includes generated native sources, objects and ELF, compiler/linker receipts,
actual wire requests/responses, independent oracle bytes, and exact executed
source/input snapshots. Every archived member was read back and checked for
its complete bytes and mode.

The preceding fresh attempt was killed by SIGKILL during the qualifier after
31.6 seconds, before it wrote a numerical report. Its cause is undetermined.
Its original process logs, generated sources and three builds remain in
`evidence/interrupted-20261206/manifest.json` (262 files, two parts); it receives
no numerical qualification. The failed run did not emit its final source-input
record, so its retention receipt explicitly records that provenance limit.
The successful retry keeps all 1,120 required cases and uses the identical
native source and executable hashes.

The verifier reads archives without extracting or executing their contents.
Its pass certifies retention integrity; numerical qualification comes from the
actual recorded native and independent Torch execution.

```bash
python -I -S -B tools/current_runtime/half_tanh/ci.py \
  --prepared-runtime /path/to/fixed858 \
  --oracle-python /path/to/locked-torch/bin/python \
  --install-report /path/to/pytorch-install.json \
  --output /path/to/new-half-tanh-run

python -I -S -B tools/current_runtime/half_tanh/evidence/revalidation-20261206/verify_archive.py
python -I -S -B tools/current_runtime/half_tanh/evidence/interrupted-20261206/verify_archive.py
```
