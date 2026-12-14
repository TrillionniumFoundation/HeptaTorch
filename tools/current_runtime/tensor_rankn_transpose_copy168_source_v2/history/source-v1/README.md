# Finite rank-N transpose_copy.int source increment

Status: INACTIVE SOURCE DRAFT. This candidate has no actual SOURCE job, cold build, Oracle, native Tensor run, or pure replay.

This package adds `transpose_copy.int(Tensor self, int dim0, int dim1) -> Tensor` through wire 168. Its finite domain is CPU, no AD, rank 5 through 64, and public dtype IDs 0/F32, 1/Bool, 2/I64, 4/F64, 5/Half, and 6/BF16. It normalizes dim0 before dim1, exchanges the dimensions, and creates a contiguous result through the existing independent Storage/Version allocator path. Equal dimensions still copy.

## Complete source relationship

Parent: 1,565 functions, 5,119,719 bytes, SHA-256 a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661, actual Git cb27712233b401b9112c8e2c7c693a42720a7bef.
Candidate: 1,572 functions, 5,143,100 bytes, SHA-256 14fc782a3230d17d8a1a88d009dd197245729e7b4ec95b0c5de8d8efa0e109e6, actual Git f93c453cfc59801fc771c24dd7b141157b3a8303.

Seven functions are appended. Only the original command function changes, and its whole prior body is retained under a new dispatch name. All other 1,564 function bodies, their order, and the source prefix remain byte-for-byte equal. The previous command preserves all earlier operations, including wire164/165/166/167 and data_alias.

`derivation.json` contains the complete old/new helper bodies, strict edits, parameter propagation, dispatch bodies, and exact appended bytes. `project.js` reconstructs the entire candidate and recovers the entire parent. It calculates an operation closure of 111 functions with no external calls, and a delegation closure of 1,313 functions with the three original external calls rng_unit64, round_bf16, and round_f16. `increment.hepta` is the exact appendix; the two command files contain the only changed pre-existing function.

## Actual development evidence

The full source composition and inverse were executed in V8 against the complete parent and candidate. A structural checker read all eight new/changed bodies and checked SSA blocks, call signatures, types, and edges; the largest block has 14 parameters. This is not a production parser or compiler result.

The bounded interpreter executed the actual shape, offset, and unchanged signed-dimension helper bodies. It checked 54 dimension inputs, 12 layouts, 160 exact element addresses, 16 address refusals, and 72 raw dtype-copy records totaling 4,000 bytes. Independent Cartesian coordinates provide expected addresses. Four one-edit geometry defects were actually rejected.

The model implements primitive reads/writes/copies over a bounded buffer. It does not execute the HIA allocator, Owner system, transaction dispatcher, audits, or release paths. `lineage/owner-source.json` carries seven complete unchanged helper bodies and the static allocation/ownership relationship, with actual Owner execution explicitly null.

The source inverse checker initially rejected a derivation metadata anchor whose after-text appeared at both response sites. The corrected metadata names the entire failed-response SSA assignment. `checks/anchor-revision.json` preserves the original failure, both complete derivations, and the two exact JSON-field changes. The HIA candidate did not change.

## Upstream and full-acceptance boundary

`upstream/evidence.json` pins complete PyTorch files at 31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 and includes the full schema stanza, copy-kernel generator class, dense transpose function, and derivative stanza. The generated kernel calls transpose and clones its result with Contiguous memory format. This finite implementation constructs that dense copy directly.

`coverage-gap.json` records the requested 1feedc6 snapshot: 2,590 schema declarations, 688 derivative declarations, 10 IN_PROGRESS and 7 OPEN full-acceptance gates, and an empty complete-verifier registry. Declaration counts are not HIA helper counts. This package changes no compatibility status and adds no complete API or derivative qualification.

## Reproduction

JavaScript files are factory text for the existing V8 host. Create the codec with `new Function(hashCodecText)()`; create the composer with `new Function(projectText)()`; call `project(parentText, JSON.parse(derivationText), codec)`. The result's entire candidate must equal `runtime.hepta`.

The geometry model consumes `checks/geometry-input.json`, which includes the exact three interpreted bodies and the interpreter/fixture source. The structural checker consumes the eight new/changed bodies and the composer's full function map. Complete executed reports are included.

## Remaining qualification

`validation-plan.json` freezes all 72 finite value cases and two release orders per case. All execution requests and actual SOURCE/cold/Oracle/native/pure authorities remain null. Future work must run this candidate's production parser/SSA/partition/limits, calculate the actual partition count, build its own fresh ELF, and compare against pinned-reference observations through independent frame/Owner decoders.

Native validation must cover independent Storage and Version identities, source/output mutation in both directions, both release orders, empty outputs, equal dimensions, complete Owner cleanup, and allocation/format refusals with full transaction rollback. The 144 lifecycle instances are planned, not executed.

Noncanonical Bool bytes are intentionally present in the model. Their official transpose_copy behavior has not yet been observed. Any difference must be resolved from original reference output. Empty Storage identity must be read from the storage object rather than the zero data pointer.

Rank 0 through 4, rank above 64, private dtype 3, AD leaf/view inputs, generated out variants, other dtypes/layouts/devices, nested views, and derivative semantics remain outside the finite increment. No previous ELF qualification transfers. The public default and Git refs are unchanged; ROOT owns subsequent publication and execution.
