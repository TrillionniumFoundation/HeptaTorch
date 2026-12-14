# Native rank-N preserve-format clone qualification

This suite qualifies opcode 185, version 1, action 1 against actual CPU
`torch.clone(input, memory_format=torch.preserve_format)` observations. The
bounded contract admits F32 (0), Bool (1), I64 (2), F64 (4), F16 (5), and BF16 (6),
ranks 0 through 64, roots and retained views, with autograd disabled. The eight
request words are `(185, 1, 1, source_handle, 0, 0, 0, 0)`.

The output must have fresh Tensor, Storage, and Version objects, zero offset and
version, and no view or autograd attachment. Complete source-owner witnesses
must remain unchanged. Releasing the source must leave the output usable, and
releasing all live handles must return the owner to its empty state.

## Actual qualification

The complete frozen populations, without a case limit, passed against the fixed
1888-function, 35-object Bool-corrected image. The exact build identity and
original report hashes are in `reports/qualification.json`.

| Population | Cases / calls | Values | Native sessions | Frames | Complete Owner observations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main six-dtype matrix | 2,817 / 2,817 | 324,060 | 177 | 14,262 | 14,085 |
| Separate Bool path probe | 244 / 244 | 13,854 | 16 | 1,236 | 1,220 |
| Controls | See below | Actual reference results | 12 | 456 | 522 |

All native sessions exited with code zero, complete input/output/error EOF, zero
stderr and no unconsumed output. Each of the two numeric matrices and the
controls has a passing physical replay that consumes every original frame and
complete Owner observation without executing Torch or the native program.

The main population covers every rank, arbitrary strides on empty and singleton
tensors, dense and gapped axis permutations, equal-stride size ties, zero-stride
overlap and broadcast, retained-view and allocation-recovery references, both
half formats' entire 65,536-encoding spaces in dense and gapped layouts, raw Bool
bytes, signed zeros, infinities, subnormals, and NaN payloads. Expected output
bytes and strides come from actual Torch. There is no Python clone or output
stride model.

The independent Bool population covers scalar byte values, vector boundaries
1/2/7/15/16/17/31/32/33/63/64/65/127/128/129/256, strides 0/1/2,
transposed/gapped/overlapping layouts, and ranks 4/8/64. It was added separately
without changing the original 2,817-case population or its observations.

## Preserved first failure and correction

The first compiled candidate copied noncanonical Bool bytes literally. Actual
Torch normalized those bytes to zero or one. The original native comparison of
`bool-raw-vector00` failed the unchanged physical-byte and logical-byte gates;
the mismatch, original assertion, request/response frames, full owners,
termination record, executed image, and 45 source/build snapshots were retained.
`reports/first-bool-failure.json` preserves that failure as a failure.

The separate 244-case Torch probe observed the same zero/nonzero normalization
across scalar, vector, tail, broadcast, overlap, and permutation paths; 181 cases
changed byte representations. Production was corrected only in the new clone
store for dtype 1. The other five dtypes retain their original bits. The complete
main matrix, separate probe, controls, and replays then passed without relaxing
the original byte predicates or altering the reference population.

## Layout and physical controls

Actual dense, empty, and singleton results preserve their input strides,
including admissible large or zero strides. Non-dense output follows Torch's
stride ordering. For example, shape `[2, 3, 4]` with strides `[24, 2, 6]` produces
strides `[12, 1, 3]`. Equal input strides `[1, 1]` produce `[1, 2]` for shape
`[2, 3]` and `[2, 1]` for shape `[3, 2]`. Every example is covered by literal
reference bytes and complete native owner inspection.

Controls cover all six admitted dtypes:

- 150 malformed, invalid/stale-handle, and late-failure rollback transactions.
- 60 retained-view clones across ranks 0, 1, 4, 8, and 64, including two live
  independent outputs and continued validity after destroying input handles.
- Six real allocation failures followed by six small successful clones in the
  same processes. The actual child address-space limit was 20 MiB; original
  `/proc/<pid>/limits` files are retained. The failing source shape was
  `[4096, 4096]` with valid zero strides, and recovery used actual Torch output.

## Reference custody

Both collectors imported the fixed official CPU Torch 2.15.0 wheel at upstream
commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. They held the private exclusive
lock before importing Torch and bound the interpreter, `sys.prefix`, and imported
Torch path to the actual private installation. The unchanged original custodian
checks all 12,567 immutable wheel members. The complete copied-file inventory
independently derives and checks the support population, file hashes, lengths,
modes, and paths; this installation contained 4,957 support files and 17,525
total files. Complete before/after inventories were identical for both runs.

Each `reference-manifest.json` pins the five complete files from its own actual
run: observations, reference report, copied-environment manifest, and before/after
inventories. The Bool probe has its own manifest and schema. A fresh environment
must preserve the checked-in manifest as historical evidence and produce a new
manifest from a complete actual collection; it must not manufacture historical
installation counts or observations. Collector and pinning output paths use
exclusive creation to prevent silently replacing an earlier run.

## Source and image binding

The test build wrapper invokes the full production reader. It preserves all
compiler, linker, module-input, process, and complete byte-comparison gates and
requires the new image's exact profile. The production reader also reverses the
new module back to the fixed 1877-function parent source. The two separate fixed
cold builds have 112 complete byte-identical products and 36 original compiler
or linker process records each; cross-image controls reject the old Bool-wrong
candidate. Those production records are maintained with the production module.

| Artifact | SHA-256 |
| --- | --- |
| Native ELF | `d39f5c06df064e300fc11ddf31fa150cc3c2f330d8fdc4c4f6d732618c05433d` |
| Aggregate HIA | `2dccbac588322b938b8751412b8c9ef5e68ce7ca25ff233bff4764b3f8bdac4a` |
| Production profile | `8e04304152d22de48e81a7e1c39162e11be9743b9f89fd6ec8dfcd1fd30cd4a2` |
| Production build reader | `c7f53ca67983c8e98dae7d6209d30b07037b9bfb1d5797f86c9650051156ba44` |
| Main population | `9a417eb5f1f47900303a0dacdae47bc74dd9468adbfdddd7a276e7c277c584d7` |
| Bool population | `b457b3596bd10af6912cf93bc51d4e3b39a2d4dccc24f68513688b99454b7c6e` |

The physical replays use an independent wire decoder and the same semantic
checker as the native controller. They are not a second independent numerical
oracle. Parent numerical qualification is not inherited from the inverse-source
proof; the separate `rankn_clone_parent_v1` suite reruns inherited operators.
This bounded result does not qualify autograd, another memory format, CUDA, the
whole runtime, or a complete PyTorch rewrite. Production and qualification
reports keep `runtime_qualified` and `full_pytorch_rewrite_complete` false.
