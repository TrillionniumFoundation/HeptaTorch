# Native HIA rank-N triangular execution

The exact HIA2275 triangular image passed the complete frozen population of
4,944 actual-PyTorch comparisons: 4,836 successful forward outputs and 108
rank-zero/rank-one refusals. Every original request, response and complete
Owner observation also passed a separate pure reader. This result qualifies
the declared forward `tril` and `triu` scope on the exact image below.

## Executed scope

The implementation is in
[`rankn_triangle_v1`](../../tools/current_runtime/rankn_triangle_v1/README.md).
It provides rank 2 through 64, F32/Bool/I64/F64/F16/BFloat16, both signed
64-bit diagonal extremes, contiguous and strided sources, transposes,
nonzero storage offsets, overlapping/zero-stride views, and empty tensors.
Each accepted result owns a new contiguous Storage and Version. Gradient
requests are explicitly refused before output allocation.

| Completed gate | Actual result |
| --- | --- |
| Two independent application cold builds | 41 units, 84 real compile/link processes, 130 complete artifact identities equal |
| Fixed actual Torch population | 4,944 cases; 4,836 success and 108 rank errors |
| Native HIA differential and lifecycle execution | 36,145 frames, 34,367 complete Owner observations, 4,978 rollback frames |
| Explicit controls | 8 protocol refusals, 24 autograd refusals, successful-prefix and mutating-prefix rollback, 2 same-frame extreme-diagonal copies |
| Complete pure replay | 74,604 complete files and 24,023,357,808 logical Owner bytes read; no HIA or Torch process launched by the reader |
| Build-after-execution check | All 60 bound input files, 4 child reports, original stage streams and 130 paired artifacts unchanged |

The case list and numerical predicates were frozen before the initial CI run.
The fixed reference is official CPU Torch 2.15.0, source
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, observed under the pinned
AVX2, single-thread configuration. The local fixed run reused the complete
original actual observations from CI run
[49560611114](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49560611114).
That reference collector checked all 12,567 immutable official installed
members before and after execution. The original CI contains the initial private-Python/support records. Its
final support-environment check was not reached after the native Bool failure;
this local result therefore does not claim complete private-support custody.
The local reader does not claim to have launched Torch again.

## Actual failure and correction

The first CI completed both builds and the full actual-Torch population,
then failed its native comparison on noncanonical Bool storage. A retained
input byte such as `3`, `127`, or `128` was copied without normalization;
the fixed upstream triangular kernel reads through `c10::load<bool>` and
stores the Boolean value as `1`.

Commit
[`d3834891`](https://github.com/TrillionniumFoundation/HeptaTorch/commit/d3834891ac4027da2df4a006e61c905bf27da6b7)
selects the existing checked Boolean-normalizing store. Other selected
numeric words retain their exact original bits. The unchanged 4,944-case
population then passed on the newly built image. The first failed native
observations and the original complete CI artifact are retained; the
[failure record](../../tests/rankn_triangle_v1/first-ci-failure.json) remains
in the repository.

## Exact identities

| Object | SHA-256 |
| --- | --- |
| Complete parent2269 source | `184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839` |
| Complete triangular HIA source, 7,102,498 bytes | `b7e8290af670f764eadc12eb4359f164e88edb7b1e4eedce4bd90d1809e3f611` |
| Native executable from both builds | `31c78c6eaf7506bf0b3b5e3e7422d4aa7ecafa2ae0445dd36d1033a66d508e32` |
| Frozen case population | `a7d8fd4dc4251343feb7a4890d30cbb37a8e8211b59877722db4f7fb80b45acc` |

The composer reconstructs the complete exact parent and checks every
inherited non-dispatch function byte for byte. Five new functions and one
retained dispatcher alias account for the six-function increase. The function
count alone does not identify an image: the separate SGD weight-decay image
also has 2,275 functions and has different source and executable identities.

The machine-readable [local qualification](qualification-local.json) binds
the unabridged build, reference, native, replay and final recheck reports.
Their complete original data is preserved in the Library archive recorded
there. The local compiler/linker binaries are the exact source-built tools
recovered from the first CI artifact; this local run performed two complete
application builds, not a new local compiler bootstrap.

## Integration boundaries

The dedicated
[workflow](../../.github/workflows/hia-rankn-triangle.yml)
reconstructs the parent, builds the fixed compiler and both linkers from
source, performs the two application cold builds, collects fresh private
references, executes every case, replays all originals, and rechecks inputs
and the private reference installation. CI status is recorded independently
from the completed local result.

The exact2275 image has not yet rerun the complete ancestor training or
original35-group suite. Out/in-place variants, triangular backward,
accelerator kernels, public Python/C++ bindings and full dispatcher semantics
remain implementation work. Subsequent unified training images require their
own native execution; this result does not transfer to them by function count
or source inclusion. Whole-PyTorch acceptance remains governed by
[`full-acceptance.json`](../../compatibility/full-acceptance.json).

## Independent CI completed

[Official run49565876832](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49565876832)
completed successfully on the corrected implementation commit. It rebuilt the
fixed HIA compiler and both linkers, reconstructed the full parent source,
cold-built both applications, collected fresh actual Torch references and passed
all 4,944 native cases and complete replay. Its final private-environment check
verifies all 17,467 installation files, including 12,567 official Torch members;
all eleven dependency wheels and actual imports also pass. Every application
input and both complete product inventories are rechecked after execution.

The [independent CI record](independent-ci.json) binds the exact source and ELF
to the official successful job, all original reports and the complete archive.
All 77,193 archive members / 2,025,606,822 uncompressed bytes were completely
read through ZIP CRC and SHA checks. The 599,774,253-byte original ZIP exceeds
the Library single-file limit and is retained as three verified original-byte
parts with a reconstruction script. The reconstructed complete ZIP matches the
official SHA-256 `c2c37e2cb99310a36eacc1d7d90fa496a1cceb87fc968c4f6e4d0a63b7676c63`.
The first failed CI archive remains independently retained. This new result
qualifies the declared triangular2275 gate; it does not transfer to later images.
