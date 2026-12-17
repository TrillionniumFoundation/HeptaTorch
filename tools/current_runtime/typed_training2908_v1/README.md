# Complete typed training 2908 source profile

This profile composes the ordinary low-rank Half/BFloat16 clone and gradient
implementation with the complete typed view, leaf layout, and leaf Version
runtime. Its public name is `typed-training2908-v1`; its partition prefix is
`hiatraining2908`.

The runtime still performs its tensor allocation, arithmetic, gradient updates,
graph transitions, and ownership operations in HIA. Python authenticates and
composes complete source, invokes the pinned native build tools, and records
their results.

## Exact source inputs

| Input | Functions | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| Complete typed leaf/version base | 2876 | 9,389,554 | `66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95` |
| Corrected ordinary Half clone donor | 2835 | 9,401,638 | `12ec3417d71801273b51e27e98db4808d157c7ed2fe688c45496ac7cc60636a0` |
| Composed runtime | 2908 | 9,487,277 | `e7fe1fbab404ddd98d02d3d3e8571612665be896443d4c2f8ec3644438b2ae02` |

The 60 readable `source/part-*.hepta` files contain every byte of the original
2876 base. `source-index.json` records their order, individual hashes, complete
function boundaries, and original archive provenance. The build requires no
Library download or retained `/tmp` directory.

The two source histories are distinct. The Half donor descends from
2835 → 2833 → 2832 → combined2806 → clone/view2774. The base descends from
2876 → leaf/layout2873 → capacity2849 → capacity2848 → overlap2841 and its
typed view2765 history. Comparing the complete2833 and complete2876 sources
finds 2,598 byte-identical shared functions and 64 differing shared names.
This composer does not replace those 64 bodies as a group.

## Composition and recovery

`compose.py` authenticates all source parts and scripts before creating its
output. It restores the complete2873 predecessor using the two complete
preserved function aliases in2876. It reruns the original Version composer and
requires every emitted byte to equal the frozen2876 snapshot.

It next calls the existing `half_clone2833_profile_v1` composer, which replays
the complete2774 → 2806 → 2832 → 2833 lineage from the existing repository
snapshot. The original `lowrank_half_clone_layout2835_v1` composer then applies
the two corrected Half gradient functions. No second copy of the existing2774
snapshot is added here.

`graft.py` imports a closed set of 20 complete donor helpers and wraps 11 base
entry points. It keeps an entire original2876 function alias for each changed
entry point, plus one pure read selector. This gives 2,876 + 20 + 11 + 1 = 2,908
functions. Every one of the 2,865 unmodified base functions remains byte
identical. Removing the 32 added functions and restoring the 11 aliases
recovers every byte of the original2876 base.

The ordinary Half routes apply only to complete valid low-rank owned leaves
and ordinary clone chains. Other node families call the complete original2876
entry points. The donor's incoming-edge census is rebound only after proving
that its complete function body equals the base census after a declaration
rename. The current2876 private-tensor and typed-view implementations remain
in place.

The source gate checks all function names, SSA definitions, block target
arities, native call arities, the complete acyclic call graph, the unchanged
nine external call signatures, and the complete read-only selector closure.
Actual source-composer subprocesses have complete stdout, stderr, and process
receipts. Complete original source inverses and all original donor admissions
are checked again during each composition.

## Native identity

The pinned compiler and Image16 linker produce 55 compilation units.

| Artifact | SHA-256 |
| --- | --- |
| Partition manifest | `4488b5cdfcc4569034b17e35f44b7614821bb94ecdf8545a269416b17b4b6fd7` |
| Native executable | `46adca2a4015144851a84db3f88dc98096f646b5f24e552397e92d7dd127ea25` |

Build the registered profile through the unified entry point:

```sh
python3 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile typed_training2908 \
  --output /tmp/heptatorch-training2908-new \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker-image16
```

For source-only reconstruction, invoke this directory's `compose.py` with
`python3 -I -S -B` and `--output` pointing to a fresh directory. Source admission
does not assert numerical qualification.

The exact executable above also passed the existing typed leaf layout24
fixture: 24 cases, 72 backward calls, 1,008 protocol frames, and 3,816 Owner
snapshots, with no reported failures. A fresh reference run used Torch
`2.15.0+cpu`, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, and verified
the pinned loaded Torch members before and after execution. The complete
reference report has SHA-256
`f02b4f93dcbadd2a8c63f787be801016ce5bf26b405fd9132b3d577f5236b269`;
the complete native report has SHA-256
`e4008a44f01d3376a3098ea0a488fd79356f95ccd290c0ba17d25a687acf678a`.
These records qualify those cases on this exact image; they do not replace
the full original96 gate or verify the entire historical private environment.

The unchanged normal108 observer also passed on this exact image: 108 cases,
21,060 protocol frames and 42,120 complete Owner endpoints, with zero
differences in all fourteen fields and alias relationships. A second cold
build through the unified entry point reproduced all 171 compiled/source
products of the first cold build. The original source-profile controls reject
mutated dispatch source, mutated profile pins, unknown profiles, incorrect
native tools and existing output directories. The machine-readable results
are in `reports/typed_training2908_v1/qualification.json`.

## Scope and remaining interoperability gap

The donor corrects retained ordinary-clone gradients to use canonical
contiguous storage. It also selects the first leaf gradient Version according
to the actual dense copy versus hole/overlap clone allocation path.

A concrete remaining gap is a real typed view created through opcode211 and
then passed to ordinary clone18. In this combined image the view is created,
but ordinary clone18 returns status7 for the tested Half and BFloat16 cases.
Supporting each parent route does not close that cross-route graph case.
It needs an additional implementation and same-image regression qualification.

This profile does not claim a full PyTorch rewrite, transfer old numerical
qualification to a new image, or claim that all layouts and graph combinations
are supported. Qualification records must identify this exact source and ELF.
