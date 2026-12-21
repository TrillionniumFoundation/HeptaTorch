# Native dimension movement APIs: bounded ordinary tensor increment

This packet implements `Tensor.movedim`, `moveaxis`, `swapdims`, and `swapaxes`, plus the four corresponding functional exports. The client validates and normalizes axes, then calls the existing native `permute` or `transpose` operation. Numerical data stays in the native runtime.

## Actual result and scope

The frozen 168-case plan contains 96 successful geometry/lifetime cases and 72 ordinary argument rejections, across method and functional surfaces. It covers no-AD F32, F64, C64, and C128 tensors of rank 0–4, negative/multiple axes, empty tensors, noncontiguous and overlapping layouts, alias-visible fills, versions, root/intermediate release, surviving-view use, and cleanup. The candidate matches all 168 fixed PyTorch observations with 18,448 exact compared fields. The original client lacks the APIs and has 0/168 semantic matches; all original errors and 2,744 frames remain in this packet. The candidate has 5,800 complete frames. Both sets have 168 clean native sessions.

The comparison requires exact raw values, shape, stride, offset, version, grad flags, object identity, storage-sharing relationships, lifetime observations, and exception class. Complete error messages are retained but not required to match. There is no new autograd, arbitrary-rank, exotic-index-object, default-runtime, source33, original35, or global-owner qualification.

One fixed PyTorch 2.15.0+cpu execution was captured under the finite oracle lock. Its exact source revision is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. The complete 179-file reference, request, authoritative terminal, raw/text stdout and stderr, environment pins, and binary transport receipt are archived. No reference was changed after native failures.

The native image is the already published ba739c958c5e2faae2de5e173d5c818ced17aadefdfe0ec438362b009dc5ca36 (14,163,968 bytes), restored under a fresh physical identity. No HIA source, limits, compiler, native build, or default selection changed.

## One offline public entry

From this directory:

```sh
python3 -I -S -B verify.py --output /absolute/new/output
```

The output must not exist. The entry validates every public byte and mode, reconstructs and completely decodes the archive, restores all 3,023 originals (43,478,982 bytes) under new identities, verifies the complete historical Torch transport and native terminals, runs the unchanged three-file materializer and its whole-file/old-AST inverses, then replays every request, response and observation for both 168-case populations. The original encoders/parsers and observers are used; native process creation is explicitly forbidden in the wire reader. Both full comparison reports must reproduce the archived reports byte for byte, including the original FAIL. Only local Python runs; there is no network, compiler, Torch or native invocation.

## Integration

The only production files are `source/after/_tensor.py`, `source/after/_functional.py`, and `source/after/__init__.py`. Each has its complete before file and inverse proof. They derive from main 35adcfbcf7b65ddb522ae93512068a38dbd9147c; the old Tensor is 18e1c19b809df50b2ea25ca3e7ed2d05131c9077b104cfbf58708de3e11365ff. Every prior AST node in these files and every other historical module is unchanged by this increment.

The historical execution used the frozen 11-module profile with nn b196ecc5d24ece49222d8b99d89a1c166ec728a333706b9487dd28abf6380dbd. That snapshot is evidence, not an instruction to overwrite nn. Integrate only the three named files and preserve current main nn 82cb2c5053d0e4153258ab51c796614ea942330cf8f4992d0d5d48066c887c15 and any subsequently approved independent nn increment. This packet does not claim a new nn test. The parent agent is the only main-ref writer.

## Source attribution and complete custody

The full fixed PyTorch TensorShape.cpp, native_functions.yaml, LICENSE, exact Git responses and readback pins are in the archive; the source references are indexed in `upstream/readback.json`. Axis normalization/permutation follows the documented upstream ordinary operations. All three source deltas, both native populations, both semantic comparisons, both original wire replays, frozen fixture, observers, transport records, and four native identity products are preserved. The CAS archive deduplicates identical bytes without dropping original paths, modes, or historical physical identities.
