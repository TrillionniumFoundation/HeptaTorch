# Native F32 sign and frac differentiation

This opt-in successor adds first-order reverse differentiation for contiguous
F32 `sign` (wire operation 18, graph operation 56) and `frac` (wire operation 22,
graph operation 55). The complete candidate is projected from one exact
858-function parent and contains 860 functions.

## Recovery state

The source and qualification programs were recovered after the execution
environment reset and its workspace mount changed. They are backed up on a
persistent host and published on the recovery branch. The earlier transient
raw execution artifacts are unavailable. Their reported outcomes are not
counted as qualification of the recovered checkout. See
`recovery-status.json`; fresh cold builds and full runtime qualification are
required.

## Native derivative and ownership behavior

`sign_backward.hepta` contributes explicit positive zero for every element
without reading the incoming seed value. Infinity and NaN seeds therefore do
not turn its contribution into NaN. `frac_backward.hepta` reads the incoming
F32 word with `get4` and passes it directly to `gadd`. No multiplication by
one or floating-point conversion occurs. The existing owned-contribution
path preserves the first seed's negative-zero and signaling-NaN bits; later
accumulation uses the existing gradient addition machinery.

Neither derivative saves numerical input or output values. Both use the
existing graph ownership and direct-contribution paths, including empty
outputs, repeated backwards, public-parent release, and retained intermediate
gradients. The existing forward numerical helpers remain unchanged.

The exact parent source is
`6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd`.
Its existing F32 addition fixes at `scalar_binary` and
`incoming_merge_edge` are preserved byte for byte. The projection changes
exactly `opt_in_sign_f32`, `opt_in_round_f32`, `partial_apply_node`,
`gradient_direct`, and `to_original_incoming_describe`, and adds only the
two derivative helpers. `project.verify` checks the complete candidate and
an exact inverse back to the full parent.

## Complete qualification corpus

`qualify.py` checks 518 AD fixtures and 2,072 seeded backwards, including
every selected 14 by 14 scalar input/seed combination. The corpus includes
signed zero, subnormal values, infinities, quiet NaNs, and signaling NaNs.
Each fixture exercises first contribution, accumulation, clearing, and
rematerialization. The same program checks 154 independent no-grad fixtures,
50 graph compositions, input/output mutation, invalid-prefix rollback,
stale tokens, the original parent AD refusals, reciprocal's separate AD
boundary, and two real allocation shortages with recovery of the same
request. Bool sign success is compared against both the native parent and
Torch, while Bool frac refusal is checked in all three.

Each operation's full 259-fixture AD corpus stays in one native process.
The program records Python/native RSS and high-water RSS, owner extent,
allocator slots and pool size, descriptor high water, descriptor pages,
and live-object counts throughout those long sessions. This retains the
original long-session behavior for direct observation.

`retain.py` adds four empty/nonempty retained-gradient cases with three
backwards each, including a backward after the only public input handle
has been released.

`mixed.py` checks all 24 ordered pairs involving sign or frac among sign,
trunc, floor, ceil, frac, abs, and round. Its 19 fixtures produce 456 chains
and 456 fanouts. The matrix fixtures include every selected 18 by 18
special-value input/seed combination. Another 48 retained-intermediate
cases each execute three backwards. Forward and gradient comparisons use
exact storage bytes, including NaN signs and payloads. Complete transport
streams, physical-owner observations, current-case failure context, and
the executed observer are retained.

## Reproduce

Use the compiler and linker hashes pinned by
`tools/current_runtime/build.py` and the locked installed Torch selected
by the installation report. Output directories must be new.

```sh
python3 -I -S -B tools/current_runtime/opt_in_sign_frac_autograd/project.py \
  --parent-source /path/to/fixed858/aggregate.hepta \
  --output /path/to/sign-frac-build1

python3 -I -S -B tools/current_runtime/build.py \
  --manifest /path/to/sign-frac-build1/source/manifest.json \
  --source-root /path/to/sign-frac-build1/source \
  --compiler /path/to/stack-module-compiler \
  --linker /path/to/generator-session-linker \
  --output /path/to/sign-frac-build1/native

python3 -I -S -B tools/current_runtime/opt_in_sign_frac_autograd/project.py \
  --parent-source /path/to/fixed858/aggregate.hepta \
  --output /path/to/sign-frac-build2 \
  --expected-build /path/to/sign-frac-build1/native/build.json
```

Cold-build the second manifest in the same manner. The second manifest
pins every source partition, object, and the final ELF. Run the three
observers with `ATEN_CPU_CAPABILITY=avx2`, `OMP_NUM_THREADS=1`,
`MKL_NUM_THREADS=1`, and `OPENBLAS_NUM_THREADS=1`:

```sh
/path/to/torch-env/bin/python -I -B \
  tools/current_runtime/opt_in_sign_frac_autograd/qualify.py \
  --repository /path/to/repository \
  --build /path/to/sign-frac-build1/native \
  --parent-build /path/to/fixed858/native \
  --parent-source /path/to/fixed858/aggregate.hepta \
  --install-report /path/to/pytorch-install.json \
  --output /path/to/sign-frac-main

/path/to/torch-env/bin/python -I -B \
  tools/current_runtime/opt_in_sign_frac_autograd/retain.py \
  --repository /path/to/repository \
  --build /path/to/sign-frac-build1/native \
  --parent-source /path/to/fixed858/aggregate.hepta \
  --install-report /path/to/pytorch-install.json \
  --output /path/to/sign-frac-retained

/path/to/torch-env/bin/python -I -B \
  tools/current_runtime/opt_in_sign_frac_autograd/mixed.py \
  --repository /path/to/repository \
  --build /path/to/sign-frac-build1/native \
  --parent-source /path/to/fixed858/aggregate.hepta \
  --install-report /path/to/pytorch-install.json \
  --output /path/to/sign-frac-mixed
```

This scope covers the new contiguous F32 first-order paths. Other dtype
derivatives, general noncontiguous inputs, higher-order differentiation,
canonical rewrite credit, and full PyTorch compatibility remain outside
this qualification. Reports retain `full_pytorch_rewrite_complete: false`.

## CI entrypoint

After the fixed858 profile of the common preparation entrypoint has completed,
the following command runs both cold builds and all four observers, then
archives the actual evidence:

```sh
python3 -I -S -B tools/current_runtime/opt_in_sign_frac_autograd/ci.py \
  --prepared-runtime /path/to/prepared-fixed858 \
  --oracle-python /path/to/torch-env/bin/python \
  --install-report /path/to/pytorch-install.json \
  --output /path/to/new-sign-frac-ci
```

The repository is inferred from the entrypoint. The prepared runtime must
contain the exact fixed858 candidate and the pinned compiler/linker under
`candidate/` and `inputs/`. The supplied Oracle interpreter path is preserved,
including its virtual-environment symlink. Each numerical observer runs in
its own Python process; the main observer's two full 259-case native sessions
remain intact.

`seed_layouts.py` adds 32 seed-layout cases and 96 seeded backwards. It checks
transposes, repeated rows, gapped strides, zero-stride broadcasts, an offset
scalar, empty shapes, degenerate dimensions, and a rank-four repeated layout.
Torch computes each logical seed's bytes through its actual contiguous copy.
The observer checks leaf and retained-output gradient bytes, storage
independence, seed-base release, and final owner cleanup.

`independent-source-review.json` is the separately executed, post-reset source
review of the exact parent and candidate bytes. It explicitly records that
it is not native execution evidence. The CI entrypoint pins that report and
all four unchanged observers before starting.

On success, `archive/evidence.tar.xz` and `archive/summary.json` contain the
complete execution, all builds and source inputs, ownership observations,
special-value comparisons, long-session memory measurements, and full
archive readback verification. A failed run keeps its actual stdout/stderr,
partial transport streams, stage receipts, and a separately labelled
`failure-evidence.tar.xz`. Upload the entire output directory with the
workflow's unconditional artifact step so failures remain reviewable.

### Explicit Int64 square continuation

The opt-in recovery image now implements out-of-place `torch.square` for the
owned Int64 CPU profile on wire operation `3/16`. The existing F32 route is
unchanged. The native word loop multiplies modulo 2^64, so overflow matches the
Int64 CPU reference without floating conversion. The source splice reverses
byte-for-byte to the exact Int64 abs predecessor; the compiler, linker and
default dispatch are unchanged.

The qualification checks 85 rank 0–4 layouts, including scalar, empty, singleton,
nonzero offset, dense permutations, holes and overlaps. It compares both
physical and logical bytes and output strides with pinned PyTorch, checks a
separate integer modulo oracle, releases both input handles before observing the
independent output, and checks exact parent refusal without an owner change.
A real memory-limit refusal must roll back the owner byte-for-byte and let the
same request complete after the limit is restored. This does not qualify other
dtypes, out/in-place variants, devices, or a complete PyTorch declaration.

### Bool square with Int64 promotion

The same wire operation admits owned Bool CPU input and returns a separately
owned Int64 result. Directly reusing the same-dtype iterator preserved the
values but produced incorrect singleton-axis strides on gapped inputs.
For Bool, the HIA route instead computes the Int64 promotion layout first,
then applies the unary iterator's contiguous, channels-last, or other dense
layout selection before performing one value pass. The temporary is metadata
on the new output, not another tensor or storage allocation. The existing
Int64 route is unchanged.

The 94 registered Bool cases compare with `torch.square(x)` and
`torch.square(x.to(torch.int64))`, reading both physical and logical bytes,
promoted dtype, strides and released-input liveness. Gapped and overlapping
views and singleton-heavy channels-last layouts are included. The pinned
reference uses [scalar pow promotion](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Pow.cpp#L26-L34),
[preserve-format copy](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorConversions.cpp#L346-L372),
and [fast layout selection](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp#L1322-L1370).
This does not change the default image or qualify a full declaration.

### Int64 truncation, floor and ceiling

The recovery image admits out-of-place CPU Int64 `trunc`, `floor` and
`ceil` on wire `3/19`, `3/20` and `3/21`. They are integer identity
operations with newly owned output, not an alias or a float conversion.
All three use the existing exact Int64 round copy and layout path. This
keeps the native kernel and existing round, floating and integral product
dispatch unchanged; `3/22` is still whole product on Int64.

Each operation compares 94 layouts with pinned PyTorch, checking values,
physical and logical words, dtype, strides, input immutability, storage
and version independence, and result liveness after releasing both inputs.
All three independently force a real memory refusal and require exact
rollback and replay. These tests do not qualify any default/runtime
activation, mutation variants, or full operator declarations.
