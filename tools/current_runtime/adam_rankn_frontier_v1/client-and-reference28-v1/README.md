# Isolated high-rank F32 Adam client and fixed Torch references

This package contains a prepared client14 candidate and a new, actual fixed-PyTorch reference run. It does not activate the candidate in the production client, execute a new HIA image, or add a qualified declaration.

## Client source change

The original complete 14-file client comes from the fixed low-precision SGD v5 client. Its original optim.py is 42,118 bytes, SHA256 e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43.

The candidate changes only the Adam class description and the Adam._parameter rank limit/error text from 4 to 64. Its optim.py is 42,121 bytes, SHA256 c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d. The other 13 files are byte-identical. F32, session and leaf checks, the original HTOPT067 version-word-1 encoding, opcodes 71–79, mode-5 state binding, mode-6 initialization, state publication, release, checkpoint and zero_grad code are unchanged.

The actual source preparation completed with zero exit, both EOFs and original limits (10 CPU / 15 alarm / 20 outer seconds, 256 MiB, nice 19). Wait-measured total child CPU was 0.6514169999999999 seconds. COMPLETE_CLIENT_RELATION.json preserves both entire optim.py versions, the complete changed method and the exact forward/reverse edits. All 14 outputs were parsed/compiled as Python source and read back. No client module was used against an old HIA image.

The separate HIA changes for high-rank initialization, binding and state geometry belong to the Owner agent. This client candidate must be paired with an explicitly validated new HIA source/image; its presence in this isolated directory does not enable a main-client gate.

## Actual fixed reference

REFERENCE_ADAM28.py and PREDECLARED_TORCH28.json were frozen before the single new reference execution. The reference is Torch 2.15.0+cpu, source git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2, one intra-op and one inter-op thread, on the already fixed CPython 3.12 installation.

All 15,400 installed-site files (794,430,212 bytes) were fully read and checked against the complete frozen manifest before and after. This is an installed-site inventory, not a claim about the entire system's dynamically loaded libraries. The complete Adam, AdamW, optimizer sources and wheel license used by this run are included unchanged.

All 28 ordinary F32 cases completed all nine stages, for 252 observations. Cases 0–19 cover Adam/AdamW × ordinary/AMSGrad × ranks 0, 4, 5, 17 and 64. Cases 20–27 add non-overlapping transposed and gapped parameters, empty tensors, a broadcast gradient and maximize. The first five parameter/gradient shapes and bits are exactly the existing five-case baseline; they are a new Torch observation, not a replay of the old HIA diagnostic.

The stages are initial lazy state, step 1, step 2, zero_grad(false), zero_grad(true), a no-gradient step, a newly bound valid gradient, checkpoint load into a new optimizer, and step 3 after load. Records include complete logical/storage float32 bits, shape/stride/rank/count, storage offset, absolute version counters, state tensors, state object/storage alias relations, parameter groups and checkpoint tensor identities.

The actual reference report is 2,613,812 bytes, SHA256 95882f070b24b3b6cd5631157ab184b22b4c6d8a752101b8f9bad93d7334fb5e. All 28 per-case records, the whole report, request, complete stdout/stderr and process terminal are retained. The terminal records zero exit, both EOFs, reaping, no retry, total child CPU 41.221954000000004 seconds and outer elapsed 57.06727451199913 seconds, within the original 90 CPU / 120 alarm / 150 outer seconds and 2 GiB AS bound. No aggregate-cgroup qualification is claimed.

The reference independently records that transposed dense parameters have transposed moments, gapped parameters have contiguous moments, empty parameters still advance state/version counters, and loaded state tensors share the previous optimizer's tensor identities. These observed facts are reference inputs for subsequent native comparison, not evidence that the new HIA path already matches them.

## Preservation and installation

Every listed payload is frozen as a complete Git blob and fully read back. All entries install under this isolated prefix; no production module, registry, default profile, existing failure or main ref is replaced. The original installed-site manifest's computed Git identity initially returned 404 as a standalone blob; its exact local complete bytes were then frozen and fully read back under that same identity. MANIFEST_TRANSPORT_RECEIPT.json retains the lookup and completed custody transition.

Root is the only main-ref writer. The next gate is a new HIA image's ordinary public Adam comparison using this exact client and reference. High-rank F64, Half and BFloat16 Adam remain outside this candidate.
