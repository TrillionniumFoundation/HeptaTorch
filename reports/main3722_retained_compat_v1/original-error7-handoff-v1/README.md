# Original retained error-7 sources and exact exclusion-domain handoff

This directory collects already frozen complete source files and the completed 267-check source-body binding. It introduces no HIA change, no Owner change, and no status-6 implementation. It is a source handoff for the separate Saved-Version error-6 work.

## Exact source files

- Owner-latest.hepta is the complete 23,247-byte Owner from the previously frozen retained preparation. Its SHA-256 is 4e0ee386d17eb8fcc08a1549cc14131a666be8dc9aea0fba987eff9e2796119d.
- error7-helpers.hepta contains all four complete original definitions, in request/select/audit/prepare order, without separators added. Each definition is also supplied as its own unchanged .hepta file.
- helper-owner-inputs.json contains the complete old 19,708-byte Owner, complete latest Owner, all three exact Owner source edits and both inverse results, the original helper contract, and the latest original retained source lock.
- original-exclusion-input.json contains all 63 complete original predicate bodies and their recorded source origins.
- original-exclusion-source-binding.json contains the same 63 complete bodies, exact source offsets, complete callees, four part receipts, and all 267 original completed checks.
- bind-original-exclusion.js is the exact program used for that completed binding. identity.js and primitives.js are its complete fixed original dependencies.
- original-source-index.json is the complete exact donor index; its four source-part blobs are external inputs for replay and are listed in the manifest.

The individual helper files concatenate byte-for-byte to error7-helpers.hepta. The selected Owner and helper aggregate are byte-for-byte the corresponding complete_latest_Owner and complete_helpers strings in helper-owner-inputs.json.

## Completed source check and replay interface

The original completed status is PASS_COMPLETE_ORIGINAL63_BODY_SOURCE_BINDING, with 267 checks. Its fixed donor is the published 3,435-function Bool-plus-ordinary57 source: 11,275,912 bytes, SHA-256 598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a, publication eeddfc9ab57e190247628332983673262e93f944.

The receiver freshly fetched and verified all four donor parts and found each entire selected function exactly once. The exact ranknf32dag_extended transitive population is 63 bodies; it has 237 distinct internal edges, 930 call sites, no external calls, and an acyclic call graph. The receiver used a bounded carry to locate definitions across part boundaries. It did not concatenate or rehash the whole 11.27 MB donor in that scan; the complete published index and independently verified four part hashes retain the whole-source provenance. The raw generic maximum_DFS_depth field is preserved in the original result; it is not used as a longest-path claim.

The existing program signature is:

    bindOriginalFreedExclusionBodies(
        inputRaw, indexRaw, fetchBlob, identity, primitives, checkpoint
    ) -> Promise<completeSourceBindingReport>

inputRaw and indexRaw must be the exact complete UTF-8 strings from the two named files. fetchBlob(blobSha) returns the complete UTF-8 text of that immutable Git blob. checkpoint is optional and receives part-progress metadata. Instantiate the exact dependencies as follows:

    const identityObject = new Function(files["identity.js"])();
    const identity = identityObject.identity;
    const primitives = new Function(
        files["primitives.js"] +
        "\nreturn makeRetainProductionReviewPrimitives;"
    )()(identity);
    const bind = new Function(
        files["bind-original-exclusion.js"] +
        "\nreturn bindOriginalFreedExclusionBodies;"
    )();
    const result = await bind(
        files["original-exclusion-input.json"],
        files["original-source-index.json"],
        fetchBlob, identity, primitives, checkpoint
    );

The original complete result uses JSON.stringify(result, null, 2) plus a final newline. This handoff packaging did not re-execute the binder, generic controls, HIA VM, Python, native code, or Torch.

## Semantic boundaries retained from the original source

The four helpers recognize the original tightly bounded single ordinary57, retained F32 rank-5-through-64, already-freed-root path. They require the original request frame, original node/seed predicates, the original exclusion domain, the freed marker and absent Saved references, retention state, and complete normal-return audit. They perform the original retained-root capture/finish path. The Owner's existing retained commit branch returns error 7. Clean decline returns to the original entry path; failed trials and growth retries retain the original discard/reclone behavior. The original ordinary142 path is not replaced by this handoff.

These four helpers do not execute a downstream matmul VJP prefix and do not establish correct error-6 partial-gradient semantics. Changing the Owner to accept status 6 without a separately witnessed failure origin and complete temporary-work/hold cleanup would not be justified by these artifacts.

The original exclusion predicate is not equivalent to a same-named current-main function merely because its ABI or declaration is unchanged. The 63-body file fixes its full original transitive implementation. A local tentative 44-reuse/19-clone mapping has not been installed or qualified and is not part of this handoff.

The published normal-retained whole3727 source is independent: 11,992,049 bytes / 98d165ad55f57230f8c56617aca23fde128e73682375fbddfc945ba818d36836, publication 2a8d400f76156e0bb9035dd3ad5f6bef1388740f. That source does not contain the four original error helpers or this 23,247-byte Owner. Current-main state_header includes default-scalar dtype at offset 4072, with public opcode 60080 and values 0/4; its family rules remain separate. Exact main compatibility and public default-4 behavior must be preserved in a later integration.

## Actual error-6 evidence remains a failure

The actual combined22 diagnostic is 7f9caeb9596652a1d5e7baad0de955d1c7d3aa4e, 890,502 bytes / 13c59ffe81f3ab17907328aed4b757c250f58771f803ba9c5535a2e45ee56d1b. The complete compact summary is 9a184647ca7912463c21a21be93923fe97ac1e4e, 14,875 bytes / cc7e6f4fd965c1d2394faf4dea39c02257ca20448b4e289433677c3808807418.

For the original cases 13 and 21, native status 6 preserved the full committed Owner while actual Torch left a.grad and b.grad null and assigned c.grad. That qualification failure is unchanged. This handoff neither claims the discarded native trial's c.grad was measured nor substitutes a null c.grad for the real Torch result. Existing error-7, native, source-model, and transport qualifications are not transferred to a future error-6 implementation.
