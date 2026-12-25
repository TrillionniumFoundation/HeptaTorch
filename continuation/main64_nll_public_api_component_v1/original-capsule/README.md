# Ordinary F32 NLLLoss — frozen HIA source and 252-case evidence

This namespace contains the independently tested ordinary CPU F32 NLLLoss candidate. The original frozen matrix passed **252 / 252**, with **252 complete Owner audits and 252 fresh native wire replays**. Its native image is **16,777,216 bytes**, SHA-256 **5433bb1555843b293f584104e98d779450f3356e7603355be700e38693c1fc4c**. All **42,465 compared F32 fields have identical raw words**.

The scope is the frozen functional and module controls: normal rank 1–4 input and Long target shapes, weighted and unweighted loss, none/mean/sum reductions, ignored targets, dense and noncontiguous layouts, empty and IEEE inputs, first-order gradients, repeated backward, Saved mutation errors, module buffers and state save/load, constructor and public-call errors. Invalid lower-rank inputs are retained as error cases. All numerical computation stays in HIA; the Python client provides the public API and lifecycle bindings.

This is a bounded NLLLoss qualification. It does not qualify all loss functions, all autograd cases, all PyTorch contracts, or the complete CPU backend. No previous image's behavior score is inherited. The capacity components have source derivation and cold-build evidence; this package does not claim new broad behavioral qualification for those other operators.

## Implementation and source provenance

The direct NLL increment against the frozen 5323 parent changes three complete HIA functions and adds three functions. It adds `functional.nll_loss`, `nn.NLLLoss`, and the observed `NllLossBackward0`, `NllLoss2DBackward0`, and `ViewBackward0` bindings through the actual existing NLL graph operation. Three client files change; eleven remain byte-identical to that parent.

The Saved diagnostic route uses the real failure handle, live NLL consumer, original input and Long target parents, public Saved weight metadata, exact Storage/Version/offset/extent bindings, and full typed and reference-count validators. Its narrow metadata branch follows the existing tracked F32 leaf construction contract. The dedicated target and weight tags preserve the separate Dropout and Pool protocol assignments. It does not remove graph references or suppress version mismatches.

The original frozen CPU reference reports `grad_input must be contiguous` for the tested rank-4 spatial-transpose backward cases. The native preflight reproduces the existing output-gradient allocation layout rule and its error priority, after the original Saved checks and before gradient allocation. This is documented as behavior of the fixed reference build and these controls.

The independently combined source includes the ordinary F32 capacity component from d9ff through 8b21 and cfcd. Fourteen old capacity bodies and nine helpers are composed by complete function bytes; the NLL and prior Frac components are preserved. The capacity combination preserves the NLL-v6 module dependency graph. Original owners, typed ABIs and all fourteen limits remain unchanged. The image currently has **zero bytes of headroom** under the fixed 16 MiB image limit.

## Restore and verify

The commands below use Python's standard library. Assertions must remain enabled, and each output directory must be new.

```sh
python3 -I -B -S restore_source.py --output restored
python3 -I -B -S verify_source.py --package restored --inverse-output inverses
python3 -I -B -S verify_qualifications.py --package restored --output compared
python3 -I -B -S verify_privacy.py --package restored --namespace .
python3 -I -B -S REBUILD_SOURCE.py --package restored --output cold
```

The restorer verifies exact namespace membership, every shard, compressed and decoded payload hashes, and all restored file bytes and modes. It rejects duplicate JSON keys, unsafe paths, links and existing output directories.

The source verifier reads all **82 source files and 14 client files**, checks **4,364 definitions across 64 units**, typed imports and owners, all original limits and **24,149 external call sites**. It reconstructs five complete source/client donors: NLL source v6, cfcd capacity, common 4b2f, original 5323 and NLL source v2. Each inverse includes aggregate runtime, exact module declaration envelopes, every function, manifest and all fourteen client files. The direct NLL complete functions and client diffs are also visible under `changes/`.

The qualification verifier reruns the original comparator on stored observations. It verifies all **7261 evidence members**, all per-case RESULT records, complete request/response equality against the captured fresh replay, **92314 request frames**, and **1003 Owner replay reads**. It checks the original **0 → 40 → 214 → 252** history and retention of earlier passes. It executes neither HeptaTorch nor Torch.

The cold rebuild runs the pinned compiler and linker in **65 fresh processes**. It checks all 64 object files and the final image against the frozen products, reconstructs the complete link request and verifies all 24,149 relocations under the unchanged limits. It does not execute the rebuilt image or Torch. Bundled tool binaries target Linux x86-64.

## Failure history and public evidence projection

The original baseline failures, client-only 40/252 result, source-v2 214/252 result, source syntax and SSA failures, superseded diagnostic protocol candidate, failed source-v6 link, and the parent-intake checker refusal remain historical failures. None is relabelled as a pass.

Source, client, worker and comparator bytes are exact. Case values, numerical words, error messages, comparison tolerances and all Owner/replay predicates remain unchanged. Personal paths, private addresses and private host identities in evidence reports and logs are projected to stable placeholders or portable member names. Nested JSON strings, Python literals and declared hexadecimal/base64 streams are examined after decoding.

The public PLAN changes only private location identities. The top-level `plan_sha256` fields of the five stored reference/actual aggregates are rebound to that exact public PLAN projection. This identity update is recorded separately from semantic data; the complete private forward and reverse field ledger verifies the originals. All case and comparison-policy fields remain exact.

Each projected evidence member records both its original private hash and the new public hash. Complete originals and the reversible private ledger stay in the internal handoff. The public package proves its projected evidence and exact source membership; it does not claim to reconstruct private original log bytes. H job identities, launch nonces, terminal states, exits and original stream-length commitments remain distinct from projected public stream hashes.

The source namespace is frozen after publication. Later integration, new image qualifications and CI records belong in separate namespaces.
