# Native triangular writes over common2322

This separate package adds opcode 60013 without modifying frozen predecessor packages. Composition preserves all 2322 original functions, introduces seven functions plus a retained original dispatcher, and recovers every byte of the complete original source. It checks the complete dependency closure and proves literal 60013 was absent from the entire parent.

The parent is 7,224,098 bytes, SHA256 `c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e`. Data loading, signed-diagonal masking and writing run in HIA machine code. Python prepares request fixtures and independently reads raw memory; it does not calculate tensor results.

## Initial protocol

Each request has eight u64 fields:

`(60013, 1, action, source_handle, destination_handle, diagonal_bits, 0, 0)`

Actions 1/2 are tril/triu out=. Actions 3/4 are tril_/triu_ and require destination_handle=0. The whole header is validated before handle lookup. Success returns the existing destination handle, no payload and no additional public reference.

The bounded contract requires the same dtype and exact shape, ranks 2..64, and dtype IDs 0 F32, 1 Bool, 2 I64, 4 F64, 5 F16 and 6 BF16. Diagonal accepts all signed 64-bit values. Destination layout uses the original sufficient stride-span nonoverlap check, covering contiguous, transposed and gapped maps. This check is not complete recognition of all possible nonoverlapping layouts.

Separate Storage is accepted. Nonempty shared Storage requires identical offsets and strides on varying axes. Empty tensors do not access data. Other overlapping or cross-alias layouts are explicitly refused. Resize, dtype conversion and AD are outside this initial entry.

All source and destination addresses are checked in a complete first pass before the writing pass. Destination shared Version increases once, including empty tensors. The unchanged original signed mask and raw byte-width loads/stores are reused. The successor keeps selected raw Bool bytes only when source and target are the same Tensor and the HIA geometry predicate follows the fixed Torch batch-contiguity branch; otherwise selected Bool bytes normalize. The bounded population remains unchanged and actual differential qualification is still required.

Errors: malformed/unsupported header or AD/layout 7; missing/stale handle 1; shape/rank mismatch 2; dtype mismatch 5; Version overflow 8; corrupt/bounds metadata 9. The independent native gate must verify complete Owner rollback and successful-prefix frame rollback, not only visible tensor values.

## Builds and qualification boundary

Run build.py with isolated Python (`python3 -I -S -B`), fixed `--compiler`, `--linker-image16`, exact optional `--parent` and fresh `--output`. Omitting parent additionally requires fixed input32 `--linker`; the unchanged common2322 builder reconstructs its ancestors. The paired builder is a complete reversible derivation of the frozen index builder; process, binding and product helpers and the entire two-cold-build sequence remain unchanged.

Run `recheck.py --build-report /absolute/output/report.json --output /absolute/new-recheck.json` to regenerate the full inverse and read every original process/input/product again. Default reconstruction invokes the original common2322 reader too. Provided-parent mode records its narrower ancestry scope.

The first real local cold pair passed: 2329 functions, 42 units, 133 products per build, all paired products byte-identical. Source SHA256 `86a3f784a62bce204292550267720ae9ab2077222bc7ee89ec3398ad13c6a6f3`; ELF SHA256 `0b48430055a63780ecadce8044844615ce7b2c7cad200f950c1c761e203826aa`. Complete recheck read 347 files, 9 reports, 266 products and all 86 native plus 4 coordinator process records. This qualifies the build evidence only.

The independent population fixes 6660 recipes before any new native or actual Torch execution: SHA256 `69f8200e767b15b031165c731d3c3d7d365a7017bf4d838d276e34305cd90994`, with 5580 predefined bounded cases and 1080 predefined overlap diagnostics. All six dtypes, every rank 2..64, both modes/directions, retained views, empty inputs, signed extremes and 576 raw-Bool cases remain in the complete population. Unexpected results must be preserved and fixed in HIA or reported OPEN; cases and denominators must not change to fit results.

No numerical qualification, full predecessor regression, memory-pressure qualification or complete PyTorch rewrite is claimed by the initial cold builds.

## Preserved initial protocol failure and new native branch

The initial 2329-function image passed its cold builds but a real same-frame control found that its successful response returned the request-local handle encoding. The successor reads the target descriptor canonical public handle. The original failed probe and interrupted capture remain preserved; the protocol, fixtures and comparison predicates are unchanged.

The successor has 2330 functions. Its additional native Bool predicate follows the locked upstream `checkTrilTriuBatchContiguous` geometry conditions and exact Tensor identity. This accounts for selected bytes left untouched by an inplace CPU path, including the distinction between contiguity and exact default singleton strides. Official source: https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TriangularOps.cpp and TriangularOpsUtils.h in the same directory. This source analysis is not a substitute for actual reference comparison.

The recheck CLI additionally requires `--native-sha256` with the complete expected ELF identity. This keeps the reader frozen before compilation; the independent native gate fixes and passes the resulting image identity.
