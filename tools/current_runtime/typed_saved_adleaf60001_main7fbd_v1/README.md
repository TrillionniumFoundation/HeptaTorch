# Saved AD-leaf60001 on fixed main7fbd

This is an independent source candidate. It appends the existing bounded Saved-original F32 leaf operation to an explicitly reconstructed main endpoint. It does not replace the standalone 60001 application or its 8 MiB build. No compiler, product ELF, Torch, or numerical qualification has run for this candidate.

## Exact ancestry and endpoint

The repository observation is fixed at `7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88`, tree `ef7c5d747e588d13e80b3422447cea24c6e25b60`. Later changes to main are outside this package.

The original main constructors were executed in source-only mode from 173 complete pinned inputs. Sixteen original composer subprocesses succeeded and all input bodies remained unchanged. They reconstruct the typed-owned endpoint with 2,269 functions, 7,087,677 bytes and SHA-256 `184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839`. Its actual Git blob is `48ce428be3ea809eb100e528eab0c129abf78568`.

The fixed commit also contains an independently declared weight-decay successor. Its original composer produces 2,275 functions, 7,102,982 bytes and SHA-256 `f31230b6b81658a790ec9a23d5edcf7d9794834565eba62ac04abd6766a0bbf0`, actual Git `a4cfb18bab6c58d3250a0430c484d7ee43feca59`. **This 2,275-function endpoint is the parent of this candidate.** The repository has historical and parallel construction branches; neither endpoint is described as a merge of every source package. In particular the original registry contains roll228, but this parent's complete live route chain has 225/226/227/229 and does not include roll228. This package retains that fact and does not remove any parent route.

The Saved source parent is the independent 2,136-function 60001 application: 6,749,142 bytes, SHA-256 `7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25`, actual Git `db859d68c290705431888422c8eaa18e17787748`. Its previous compilation and twenty-case results are ancestry evidence, not results of the integrated candidate.

## HIA changes

The candidate has 2,296 functions, 7,169,339 bytes and SHA-256 `39cc470e7cbead686035b2f109b0c2ed9a8e246fb94c637ca1039f7ee3041acb`, actual Git `317302cb5440a1c40785e44c04822de3d4fba1f6`. It changes four existing functions and appends twenty-one. The other **2,271 complete parent functions remain byte-identical**, including the six weight-decay functions and all current family selection, numerical, gradient, storage, graph-GC and owned-SGD implementations.

| Existing function | Complete change |
| --- | --- |
| `command` | Select only 60001; all other records call an alias containing the entire current-main command body. |
| `saved_release` | Release a validated Saved60001 record through its own path; all other records delegate to the entire current-main release body. |
| `so_audit_records` | Recognize only fully validated borrowed kind-5 Saved60001 rows and the matching 192-byte Hold. All previous Storage/Version counting paths are retained. |
| `optimizer_audit` | After the original optimizer census, add Saved60001 references to the existing private-reference count before its original final comparison. The current kind-3 optimizer record path is unchanged. |

Sixteen Saved helper bodies are copied byte-for-byte from the independent 60001 source. Five require compatibility adaptations: the two complete previous-function aliases now delegate to current main; `audit_hold` first calls the main `private_hold`; `audit_private` and `borrowed_row` begin directly with the Saved60001 census because this endpoint does not contain the old no-AD Saved220 audit implementation. The full old/new bodies and inverse operations are in `whole-inverse.json`. Removing all twenty-one appended bodies and restoring the four replaced bodies recovers the complete 2,275-function input byte-for-byte. Reversing the five adaptations recovers all twenty-one original Saved helpers.

The source imports no old `typed_saved219_` or `typed_saved220_` implementation. Main's wire220/221 automatic backward routes therefore retain their original meaning. Every function ABI parameter type and order, result and effect list is unchanged at the four replacement sites. No external HIA function is added.

## State and ownership contract

The retained domain is CPU Float32, rank 0 through 4, at most 262,144 elements, a nonview leaf with `requires_grad` at save time. A Saved record retains the original node and Tensor row, including its UID and gradient binding. Each Saved token contributes one checked reference to node words 312 and 208. The owner's existing census reconstructs the corresponding reference in word336. The retained Tensor row owns Storage and Version; the Saved row borrows those identities and does not create a second Storage/Version ownership claim.

The exact Hold remains 192 bytes with magic `3544385916372079688`. A malformed Hold, handle, incarnation, dtype, layout or required graph state remains rejected. Public handle rebuilding uses the retained node and UID, without claiming that Python wrapper addresses are cross-runtime identities. The snapshot used for release validates the retained object without requiring an unchanged Version; checked unpack still invokes the original Version comparison. Releasing a stale Saved token therefore remains a defined cleanup path.

The current main family selector at state word4088 is unchanged: 168/217/218 select family217, 220/221 select family220, and 60001 is neutral. Existing mixed-family refusal, pending/claim state and transaction handling are not bypassed. Current private-Tensor, gradient retain/release and graph-release gateways remain family-dependent. Their complete bodies and relevant endpoint implementations are included in the semantic dependency review. Static compatibility does not prove every coexistence sequence: new same-image lifetime and family tests are still required.

## Source checks actually performed

1. Complete source reconstruction from the frozen main constructors; all 173 full inputs re-read unchanged.
2. Whole-parent and whole-Saved inverses, exact four replacements, twenty-one additions and sixteen unchanged Saved bodies.
3. The original typed-SSA checker on all twenty-five changed or added bodies: 387 blocks, 1,512 instructions, 392 calls and 538 branch edges; no errors; maximum nine block parameters.
4. The original Python parser and partitioner over the complete candidate: 2,296 functions, 24,620 blocks and 99,869 instructions; **42 units** including support. Original sixteen-parameter and three-result limits are unchanged. All unit imports, exports and complete function bodies were checked.
5. The fixed route census: all eighty previous constructor inputs, all twenty-five authored Python/JS/HIA sources from the nine changed current-runtime directories, two registry supplements, and all 102 resulting full source inputs. Fifty-two Python source bodies were AST-parsed. The unchanged original registry functions verified 225/226/227/229 on both whole endpoints and the one appended 60001 router/response on the candidate. Current authored routes, 302 full parent route bodies and 305 candidate route bodies were inspected. The inherited report has 459 complete historical route bodies; that is recorded separately from the live endpoint.

The original registry's five allocations and retired conflicts are retained. New allocation60001 is explicitly a source candidate. The census binds the complete old588/current595 directory lists and all nine changed trees; it does not make a claim about a future main commit or confer runtime qualification.

## Reproduction

Use the exact input identities in the review and source recovery capsules. The composer reads only the three complete input bodies and its own body, requires a fresh output, and re-reads all inputs and outputs. For the published endpoint:

```bash
python3 -I -S -B compose.py --main main2275.hepta --saved standalone60001.hepta --registry main-registry.json --endpoint weight_decay2275 --output fresh-candidate
node verify-types.cjs fresh-candidate/aggregate.hepta fresh-candidate/source-report.json fresh-typed-result.json
```

Run the unchanged `integrated_is_set_to1317_v1/partition_portable.py` with the original pinned RNG and Owner support, the new aggregate and prefix `saved_adleaf60001_main2296_v1`. This creates source units only. The route checker takes the complete `routing-inputs.json`, original 8,092-byte registry checker, both full aggregates, the candidate registry, changes and kernels, and a fresh review output directory. Its original checker source is kept unchanged.

## Execution and remaining limits

Compilation, new ELF identity, image capacity, native lifetime tests, main regressions and official same-run comparison are all **unbound**. A future main-compatible build must use its explicitly pinned image16 linker and original resource gates; the old standalone 8 MiB gate is unchanged and has not been replaced with main's result. Source partitioning plans 42 new objects plus a link. No object or ELF from either ancestor is reusable as proof for this candidate.

Meaningful next checks are the original twenty Saved AD-leaf recipes on the new image, full Owner/Version/UID and release replay, complete seventeen-field reference comparison, and independent coexistence sequences with main family217/family220, stale Version, Saved-only retention, live gradients and owned optimizer kind3. Parent main regression groups must retain their own full recipes and evidence. These tests are a future execution plan, not a claim of completed runs.

## Preserved recovery and draft failures

An executor reset erased the first source-only reconstruction's local outputs before its final SDK/report was persisted. Its retained FIRST is historical; the new reconstruction has its own recorded FIRST/terminal and physical paths. No old inode or final report was fabricated. An initial registry review copy had an extra final newline and was correctly rejected by the full input identity check. The next draft exposed an overbroad inverse-text uniqueness check because a second, unrelated `private_hold` call exists; the checker now matches the entire `v389` call instruction. Product HIA bodies were unchanged by that correction. The first route checker rejected an explicit `mode` field in one source-tree pin; its successor checks `100644` separately and keeps every byte/hash predicate. All original failures, complete draft bodies and minimal checker inverses are retained.
