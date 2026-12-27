# Unified HIA dtype and retained-rank source increments

The source overlays in this increment preserve the original 64-unit build and all fourteen typed compiler limits. They extend the independently assembled HIA runtime; numerical tensor work and gradient propagation run in the native executable.

## Reproducible source assembly

Start with the complete `0387ac47` assembly produced by the existing [complex32 and float8 package](r46-current96-complex32-float8.md). Its directory contains `source82/`, `client14/`, and `canonical-client14/`.

```sh
python3 -I -S -B tools/current_runtime/ordinary_current96_unified68ce_source_r47_v1/apply.py \
  --base-assembly /absolute/path/to/assembly0387 \
  --output /absolute/path/to/assembly68ce

python3 -I -S -B tools/current_runtime/current96_unified_retained_rank_r47_v1/apply.py \
  --base-assembly /absolute/path/to/assembly68ce \
  --output /absolute/path/to/assembly2604
```

Use fresh output directories. Both commands check the complete source and client inputs and outputs. The second overlay checks eleven complete HIA function replacements, their owners, the unchanged function population and ABI, the full inverse transformation, and the single matching-client routing edit. Both client trees retain the existing native-backed iterator.

Compile the resulting manifest with the unchanged builder and the original pinned compiler/linker, following the existing build instructions:

```sh
python3 -I -S -B /absolute/path/to/assembly2604/source82/tools/current_runtime/build.py \
  --manifest /absolute/path/to/assembly2604/source82/tools/current_runtime/source/manifest.json \
  --source-root /absolute/path/to/assembly2604/source82/tools/current_runtime/source \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/cold2604
```

The observed executable is 16,601,088 bytes with SHA-256 `2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d`. Its actual cold build ran all 64 compiler processes and one linker process, with zero reused objects. The compiler SHA-256 is `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`; the linker SHA-256 is `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68`.

## What changes

The first overlay composes the native dtype conversion, HTORCH03 complex export, and live dtype validation work into the exact `68ce9cfa` source/client population. Its own specification and qualification records retain the identity of that executable.

The later [same-image regression record](r47-unified68ce-regressions.json) documents **3,918/3,918** original comparisons and **5,176/5,176** observations in the six dtype groups on `68ce9cfa` with the frozen MF2 clients. These are separate populations. The record preserves the original result documents, process authorities and warnings; it does not transfer those results to `2604a90d`.

The second overlay composes the storage-permutation and retained-lifetime changes with direct seeded gradients across extended-rank and inline-rank views. It preserves the existing named-view extensions. Four rank-support paths already present in the source are left unchanged.

The eleven HIA changes cover retained tensor release, storage view admission, backward dispatch, normalization permutation scope, history validation, and rank-view validation. The matching Python client adds `not self._rankn` to one F64 backward routing condition; it performs no new numerical computation.

The final source has 4,431 functions, 45,179 blocks, 212,200 instructions and 24,497 external call occurrences across 64 units.

## Actual native results for 2604

Both interfaces were run against the same explicitly pinned executable:

| Original test matrix | Canonical client | Matching client |
| --- | ---: | ---: |
| Retained F32/F64 chain lifetime | 48 / 48 | 48 / 48 |
| Direct rank transitions, including four open probes | 64 / 64 | 64 / 64 |
| Native iteration and elementary gradients | 144 / 144 | 144 / 144 |
| Total | 256 / 256 | 256 / 256 |

The retained-chain matrix previously returned 0 / 48 on both interfaces for `68ce9cfa` and for the intermediate release-only image `f0aea50b`. The unchanged matrix now passes after the complete direct-seed path is composed.

The lifetime tests exercise two backward passes, explicit seeds, vector and scalar results, forward/reverse/eager releases, parent release, retained middle gradients, and final resource audits. The direct matrix includes invalid-input rejection, overlaps, empty outputs, noncontiguous selections, parent release, chained views and root mutation. Expected gradients in these matrices are elementary storage-index calculations; they are not a claim that a PyTorch reference was executed.

The exact original qualifiers are supplied next to the overlay. For each of `canonical-client14` and `client14`, run:

```sh
python3 -I -S -B tools/current_runtime/current96_unified_retained_rank_r47_v1/qualify_retained.py \
  --client /absolute/path/to/assembly2604/canonical-client14 \
  --native /absolute/path/to/cold2604/heptatorch \
  --native-sha256 2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d \
  --output /absolute/path/to/results/retained-canonical

python3 -I -S -B tools/current_runtime/current96_unified_retained_rank_r47_v1/qualify_direct64.py \
  --client /absolute/path/to/assembly2604/canonical-client14 \
  --native /absolute/path/to/cold2604/heptatorch \
  --native-sha256 2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d \
  --output /absolute/path/to/results/direct-canonical --include-open-probes

python3 -I -S -B tools/current_runtime/current96_unified_retained_rank_r47_v1/qualify_iteration.py \
  --client /absolute/path/to/assembly2604/canonical-client14 \
  --native /absolute/path/to/cold2604/heptatorch \
  --native-sha256 2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d \
  --output /absolute/path/to/results/iteration-canonical
```

Use distinct fresh output directories for the matching client. Each qualifier creates full native request/response traces for its run.

## Records and remaining work

`current96_unified_retained_rank_r47_v1/QUALIFICATION.json` indexes all six actual runs. Their complete result JSON files and outer process authorities are included. The original cold build report preserves all 65 child process records. Source assembly is separately verified and is explicitly recorded as offline work; it is not counted as native execution.

Complete raw transport archives remain separate from this source increment. Their file identities are retained in the original result records where emitted by the original qualifier. This repository increment does not claim to contain every raw trace byte.

The later [same-image 2604 regression record](r47-unified2604-regressions.json) records **3,918/3,918** original comparisons and **5,176/5,176** observations in the six dtype groups on `2604a90d`, with their exact client and process identities. These are separate populations; the original warning behavior and the earlier ELU execution's unknown terminal outcome remain preserved. The default [development entry](r47-development-build.md) now assembles this endpoint and has independently cold-built the same native bytes. The original long-running main qualifier remains open, and cast autograd still has its own fixed 3,043-case compatibility matrix. Full PyTorch replacement and full SOURCE admission are not established by the finite results above.
