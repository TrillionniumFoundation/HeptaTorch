# Ordinary F32 CrossEntropyLoss — frozen HIA source and 674-case evidence

This namespace contains the independently tested ordinary CPU F32 CrossEntropyLoss candidate. The original frozen matrix passed **674 / 674**, with **674 complete Owner audits and 674 fresh native wire replays**. The native image is **16,777,216 bytes**, SHA-256 **03898630c2b579a909656a2c4c5d8819072d51ae85755fdb72b7b441a5a669c4**.

The original comparator examined **152,670 F32 fields**. It retained **390 raw-word differences** that meet its frozen absolute tolerance of **1e-7** and relative tolerance of **1e-6**. The package does not claim bitwise equality. Integer metadata, error types and complete messages, graph class and identity, Owner predicates and wire replay remain exact. NaNs, infinities and signed zero follow the unchanged policy in the frozen PLAN.

The scope covers functional and module calls with hard and probability targets; label smoothing; optional class weights; ignore-index behavior; none, mean and sum reductions; ordinary rank 1–4 inputs and invalid lower-rank error controls; dense and noncontiguous layouts; empty and IEEE values; first-order gradients and repeated backward; mutation of Saved inputs; partial-gradient configurations; module buffers and state save/load; and constructor and public-call errors. All Tensor arithmetic and differentiation run in HIA. The Python client provides argument, graph and lifecycle bindings.

This is a bounded CrossEntropy qualification. It does not establish complete PyTorch compatibility or transfer the behavior scores of NLL, capacity donors, or any cumulative image to this image. The capacity components retain their source and build provenance, but their earlier independent scores are not counted here.

## Implementation and provenance

The CE component is expressed through the real HIA log-softmax, NLL, binary, reduction and view operations. It supports the separately frozen hard-target and probability-target paths and their smoothing behavior. The scalar-mean route uses a real HIA scalar denominator and existing binary division; its graph query returns the observed `DivBackward1` from native construction provenance. Class 45 is reserved for that class. Existing NLL classes and Saved tags remain distinct from Pool and Dropout assignments.

Relative to the frozen NLL 5433 source, the CE increment changes four complete HIA functions and adds two. Three client files change and eleven remain byte-identical. The complete query delta contains three CE-specific edits plus an independently proved selector compaction; its whole-function inverse preserves both contributions. Full before/after functions and client diffs are visible under `changes/`.

The final Saved diagnostic fix accepts only the actual private F32 LogSoftmax input role of a live NLL consumer. It checks a retired Tensor token together with the still-live Storage/Version retained by Saved references, exact offset/extent and address binding, canonical low-rank layout, the real parent and class axis, its own Saved binding, and the existing metadata and reference-count contracts. Public consumer, target and owned-input validation remains intact. The helper performs no state writes and does not clear errors or references.

The immutable capacity contributions use whole-function delegation and proven integer selector representations. All old function owners, typed ABIs, module limits and resource limits remain intact. The image has **zero bytes of headroom** under the fixed 16 MiB limit.

The fixed reference's existing NLL backward restriction, including its `grad_input must be contiguous` error for the covered allocation-layout cases, remains part of the frozen behavior. No generic typed validator or unrelated Tensor domain is broadened by this package.

## Restore and verify

The commands use Python's standard library. Assertions must remain enabled, and every output directory must be new.

```sh
python3 -I -B -S restore_source.py --output restored
python3 -I -B -S verify_source.py --package restored --inverse-output inverses
python3 -I -B -S verify_qualifications.py --package restored --output compared
python3 -I -B -S verify_privacy.py --package restored --namespace .
python3 -I -B -S REBUILD_SOURCE.py --package restored --output cold
```

The restorer checks exact namespace membership, shard hashes, the complete compressed and decoded payload, all restored bytes and modes, and rejects duplicate JSON keys, unsafe paths, links and existing outputs.

The source verifier reads **82 source files and 14 client files**, checks **4,368 definitions across 64 units**, all original fourteen limits, typed imports and owners, and **24,157 external call sites**. It reconstructs all eight complete source/client donors: `nll5433`, `capacity82cd`, `ce_client1`, `previousCE9`, `capacityClone`, `capacityForward`, `previousCE10` and `capacityRoundAliases`. Every inverse includes the aggregate runtime, exact module declaration envelopes and definition order, all function bodies, manifest and all fourteen client files.

The qualification verifier reruns the original comparator against stored observations. It checks **20834 evidence indices**, every reference and historical per-case RESULT, the complete current native request/response streams against their captured fresh replays, **287320 request frames** and **2692 Owner replay reads**. It executes neither HeptaTorch nor Torch.

The original history is **0 → 346 → 440 → 476 → 666 → 674**. The verifier checks exact newly passing, regressing and retained case sets at each transition. In particular, the 476-case stage had **56 regressions** from the earlier 440-case stage; those failures remain visible. The final transition preserves all 666 previous passes and closes the remaining eight Saved diagnostic failures.

The cold rebuild starts the pinned compiler and linker in **65 fresh processes**. It checks every object and the final image against the frozen products, reconstructs the entire link request, and verifies all 24,157 relocations under the unchanged limits. The rebuilt image and Torch are not executed by this step. Bundled tool binaries target Linux x86-64.

## Failure history and public evidence projection

All six original complete comparisons remain available, including baseline and intermediate failures. Failed source-admission attempts, the initial cold-controller failure, selector and archive-checker refusals, and the actual source-v8, source-v9 and source-v10 link failures retain their original exits, logs and identities. No historical failure is relabelled as a pass.

Source, client, worker and comparator bytes are exact. Case inputs, numerical words, error messages, comparison tolerances, and Owner/replay predicates remain unchanged. Personal paths, private network addresses and private host identities in evidence and logs are projected to stable placeholders or portable member names. The scanner recursively examines nested JSON, lists, Python literals, and declared hexadecimal/base64 streams after decoding.

The public PLAN changes only private location identities. Only the top-level `plan_sha256` fields of its seven stored reference/actual aggregates are rebound to that exact public PLAN projection. A complete private forward/reverse field ledger verifies the originals; every case, semantic observation and comparison-policy field remains unchanged.

Each projected evidence member carries the original private hash and the new public hash. Complete originals and the reversible private ledger remain in the internal handoff. The public package proves its projected evidence and exact source membership; it does not claim to reconstruct private original log bytes. H job identities, launch nonces, terminal states, exits and original stream-length commitments remain separate from the projected public stream hashes.

The source namespace is frozen after publication. Later integrations, new native qualifications and CI records belong in separate namespaces.
