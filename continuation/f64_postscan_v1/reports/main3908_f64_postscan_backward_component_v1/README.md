# F64 post-scan backward SOURCE component

This component repairs a concrete SOURCE dispatch defect in the published 3963-function image at `88c097302d19e732bf8ed74d58f12e344fd3a7d7`. The public Runtime accepts supported unary operations after a tracked F64 cumulative sum. The old unary backward loop could pass kind 63290 to the scalar default tanh VJP. For the finite example `exp(cumsum([0, 0], 0)).sum()`, the preserved old SOURCE model yields `[1, 1]`; the repaired route yields the reverse-scan contribution `[2, 1]`. These are explicitly NON_NATIVE models, not an observed Torch or native execution.

## Exact HIA change

One complete function is replaced: `f64clonejoin_previous_backward`. Its two literal edits preserve the 27 original non-dispatch blocks and add explicit vector handling for cumulative sum and sum nodes. The loop also delegates already-valid intermediate binary nodes to the original binary backward entry. Existing leaf, unary, clone, permutation, matmul and affine paths keep their original bodies and terminal helpers.

One existing function, `cumsumad_f64_v1_pullback`, moves verbatim from unit 53 to unit 49. Its complete body, ABI and identity are recorded in `function-component.json`. There are no added functions and no duplicated scan arithmetic helper. The move avoids a new unit-49-to-unit-53 dependency. The moved body has no unit-53-local shim dependency.

The two provisional whole units are included together with exact complete before images, declaration changes and reverses. Their complete SOURCE graph retains 3963 core functions, 64 objects, 44,544 call sites and 31,943 external call sites. The old image qualification does not transfer to this candidate. Root is separately constructing and checking the exact Owner probe and final composed image.

## Replay and evidence

Run the immutable JavaScript replayer using `createPostScanBackwardReplay(U).run(input, read, "all")`. The callback is `async read(blob_sha) -> complete UTF-8 raw string`. `U.identity` must return `{blob_sha, bytes, sha256}` in that field order. The finite phases are `core`, `SSA`, and `NON_NATIVE`; they can be replayed separately.

The final fresh run read 30 complete objects totaling 7,171,072 bytes. It passed 152 loader/replay checks and reproduced all three complete original returns byte for byte: 285 derivation checks, 3,585 SSA checks, and 594 finite model checks covering 47 complete scenario captures. Each generated return was captured before comparison. The fresh receipt records every complete input pin. It does not claim to preserve all successful SDK response envelopes.

The complete finite-model result, provisional graph result and fresh replay return use ordered physical parts of at most 800,000 bytes. Their manifest identities identify the reconstructed whole text; those logical whole blobs are not GET targets. All roster entries themselves are physical Git blobs created and wholly read back.

The finite models execute the complete changed loop and selected unchanged HIA bodies through the existing SOURCE interpreter. They model external Owner, Saved, allocation and terminal accumulation boundaries explicitly. They cover exp/sigmoid/tanh after scan, scalar and rank-1 through rank-4 geometry, negative dimensions, empty and singleton axes, signed-zero words, existing-gradient and clear/rebind behavior, alternating sum/scan/unary paths, clone and permutation paths, valid binary/affine/matmul parents, disabled leaf tracking after forward, stale Saved checks, and allocation/store failures. They do not emulate a complete native transaction or replace compiler, CPU, Torch, ELF or stack verification.

## Preserved scope and history

Forward acceptance is unchanged. The repair does not claim to enable the separately rejected general `(cumsum(x) * x)` tracked binary graph. It does not change public APIs, original Saved/Version/Owner implementation bodies, numerical tolerances, compiler bounds or actual qualification.

The two author header-preparation errors and their exact corrections remain in `author-source-preparation-history.json`. A preceding readonly fresh attempt has no recoverable terminal and remains unconfirmed in `fresh-attempt-history.json`; the completed fresh run has a distinct SOURCE scope. No prior actual or UNKNOWN mutation was restarted.

## Actual qualification still required

The final composed main and Owner-probe images need their own complete SOURCE admission, two cold builds, actual compiler/linker limits, full ELF relocations and stack/image bounds, existing Owner and numerical gates, and discriminating native/private-Torch post-scan cases. The new cases must compare IEEE words where signed zero matters and verify Saved/Version, retained-gradient and failure behavior against the same admitted image. Current CPython, native and Torch status is pending. Root alone publishes refs.
