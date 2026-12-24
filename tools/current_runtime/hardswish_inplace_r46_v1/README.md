# Native CPU Hardswish in place

This package adds the Float32 and Float64 CPU path for `functional.hardswish(input, inplace=True)` and `nn.Hardswish(inplace=True)`. Tensor arithmetic, mutation, saved-value capture and backward propagation run in HIA. The Python changes dispatch the command and expose its node names and errors.

The qualified image is `f6754852bcc248c42f1012afc9fded7b61995581f93425fea477803ba9ff12fc` (16,138,240 bytes): 4,219 functions, 54 compilation units, 72 source files and 22,246 external ELF calls. Each independent cold build executes 54 compiler processes and one linker process. All 14 toolchain limits are unchanged.

## Source and client contract

The source transformation starts from the Hardsigmoid image `4f35983d…` and the exact merged 14-file client from `hardsigmoid_client_integration_r46_v1`. That client includes the prior Hardsigmoid API, two Module state-loading methods and Tensor softmax/log_softmax methods.

The change replaces 19 complete existing functions and adds eight helpers in two new units. Whole-function bodies, unit import/export prefixes, monolithic function order and all 70 parent files are recovered by the inverse transformation. Seven client changes recover every byte of the merged parent client. All original function ABIs and owners remain unchanged. The source gate checks SSA uniqueness and all original limits.

The new command is 64164, its native activation kind is 65 and its public node class is 26. View mutation retains CopySlices class 23. The implementation preserves alias storage, shared versions, saved-value ownership, retained gradients and refusal effects. Its rank envelope follows the existing native in-place activation path, up to rank four for Float32 and Float64.

The final numerical correction preserves the negative quiet-NaN result of the tested Float64 infinity-times-zero path and uses the existing payload-preserving Float32 multiply helper in two scalar-multiply backward branches. Division branches are unchanged.

## Qualification on this image

Every row is tied to the exact image above. No parent behavior is transferred.

| Fixed population | Result |
| --- | --- |
| Original Hardswish controls | 208/208 |
| Public reconstruction, independent cold build and original Hardswish controls | 208/208 |
| Original Hardsigmoid controls | 208/208 |
| Original Float32 arithmetic and ordinary backward | 221 + 112 |
| Original Float32 normalization | 494/494 |
| Original Float64 normalization | 494 + 228 |
| Original Complex autograd | 2/2 and 35/35 |
| Original Complex global sum | 56/56 |
| Original training and composition | 8/8 and 52/52 |
| Original Saved compatibility and error messages | 204/204 and 42/42 |
| Original Float64 selection / Owner / protocol / fresh regression | 234 + 16 + 16 + 72 |
| Original broad numerical / protocol | 2130 + 14 |
| Original held view identity / Copy | 16/16 and 36/36 |

The Hardswish population contains 160 ordinary dtype/API/layout/gradient combinations, 32 IEEE cases and 16 saved-value/lifetime cases. Data words, metadata, identity, versions, aliases, error classes, full error text and warnings use the original exact rules. Both private and public runs complete 208 native sessions, 208 ownership audits and 208 fresh complete wire replays. Original worker, plan and comparator bytes remain unchanged; source, image, client, output and owner-helper bindings are relocated with explicit inverses.

The actual frozen Torch CPU reference has git identity `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX512 and one thread. The native worker does not import Torch or NumPy. Older groups retain their original CPU profiles and clients, including AVX2 where specified and the old opcode-57 client for Float64/Saved atomicity.

Qualification is limited to the listed fixed populations. The historical complete 35-suite/source33 collection, the remaining Saved24 output-alias cases and separate LayerNorm/cast branches are outside this package's claims. The production registry remains 0/2590 native, 0/688 derivative and 0/17 subsystem; a full PyTorch rewrite is not claimed.

## Preserved failures

The archives retain the original 0/208 baseline, the first cold-build rejection for duplicate SSA names, and the 193/208 intermediate candidate with its full differences. The final plan and comparator were never altered to remove failures.

The first public source invocation failed because an old parent report path was missing. Its successor reconstructs admission from the full generated parent proof and independently checks every parent whole-function change, ABI, owner, source member and inverse. The original failed invocation remains intact.

Some compatibility launches stopped before native execution because historical control or cold-product paths were missing. Their failed receipts are preserved. Exact published archive members were restored into fresh owned directories with reversible path bindings. Original paths and old physical identities were not recreated or substituted.

## Reconstruct, build and replay

Use the pinned interpreter, compiler and linker listed in `CONTRACT.json`. The public execution used `/usr/bin/python3.14 -I -B -S`. Prepare the Hardsigmoid source and native image through that component's public entry, and provide the complete merged client package. Their exact dependency indexes are bound by this package.

Set these variables to absolute paths:

- `PKG`: this package directory.
- `HARDSIGMOID_SOURCE`: the parent public source output containing `generated/SOURCE_PROOF.json`.
- `HARDSIGMOID_NATIVE`: its corresponding `heptatorch` image with SHA-256 `4f35983d…`.
- `CLIENT_PACKAGE`: the `hardsigmoid_client_integration_r46_v1` package directory.
- `COMPILER` and `LINKER`: the pinned toolchain executables.
- `RUN`: a fresh output directory outside all input and package trees.

```sh
/usr/bin/python3.14 -I -B -S "$PKG/reconstruct.py" \
  --parent "$HARDSIGMOID_SOURCE" \
  --merged-client-package "$CLIENT_PACKAGE" \
  --parent-native "$HARDSIGMOID_NATIVE" \
  --output "$RUN/source" \
  --source-inputs-sha256 0a2d358aff8d26d6aaea9eb52b1c3cc60247bca0cebfa0f349a71eef0fef45a2

/usr/bin/python3.14 -I -B -S "$PKG/build.py" \
  --source "$RUN/source" \
  --compiler "$COMPILER" --linker "$LINKER" \
  --output "$RUN/cold" \
  --source-inputs-sha256 0a2d358aff8d26d6aaea9eb52b1c3cc60247bca0cebfa0f349a71eef0fef45a2

/usr/bin/python3.14 -I -B -S "$PKG/run.py" \
  --source "$RUN/source" --cold "$RUN/cold" \
  --output "$RUN/fixed208" \
  --source-inputs-sha256 0a2d358aff8d26d6aaea9eb52b1c3cc60247bca0cebfa0f349a71eef0fef45a2
```

These entry paths were actually exercised. `SOURCE_INPUTS.json` pins every executable, transform, contract and fixed test input. The final `INPUTS.json` also pins the complete publication, including evidence and archives. All three entries accept `--inputs-sha256` with that externally verified index hash.

The source entry produces all 72 candidate files and the 14-file client, with full inverses. The build entry verifies every fresh compiler/linker process and all 58 expected native products. The run entry retains full process streams and exact original comparison output while checking the original 208 cases, ownership audits and complete wire replays.

## Restore every evidence file

The archive indexes describe content-deduplicated tar streams. Every original file is restored separately with one link; hardlinks and symlinks are excluded. Original permission modes and full directory membership are checked. Nine-field original physical records remain in the manifest, while restored files receive independently measured physical identities.

```sh
/usr/bin/python3.14 -I -B -S "$PKG/restore.py" --archive complete --archive-index-sha256 0e913c0d5a402f0eabdcbde621f795c9ad60b654a696894048c07e4779df9c53 --output "$RUN/evidence-complete"

/usr/bin/python3.14 -I -B -S "$PKG/restore.py" --archive public --archive-index-sha256 f12048cdd93b95511f17e012a348f03e9a9bc5054652ab54a5834ca6082d20f9 --output "$RUN/evidence-public"

/usr/bin/python3.14 -I -B -S "$PKG/restore.py" --archive structural --archive-index-sha256 3369de544be3a68861e932aa09d751c5797ca63d70794e268c74f62da5c5e90e --output "$RUN/evidence-structural"
```

The complete archive contains private source generations, controls, the actual Torch reference, baseline, intermediate failures, numerical regressions, source/cold bindings, exact input recoveries and full durable process receipts. The public archive contains the first failed public source attempt and the successful reconstruction, cold build and 208 run. The structural archive contains all four same-image groups, their original missing-input failures and exact recoveries, and the full earlier restoration records.

Actual restoration was executed for each published archive. `QUALIFICATION.json` records report pins, counts, durable authorities and restore results. `evidence/RAW_FILES.json` maps raw report copies and lossless encodings. Original bytes, modes, membership and nine-field stability are checked before and after archival and restoration.
