# Current4470 Adjoint: complete original-population diagnostic

The current4470 semantic endpoint passed the original Adjoint diagnostic with all **1115 controls, 745 complete legacy trace matches and 17 relation negatives**. The original 13,314-byte model, 15,125-byte VM and 11,870-byte driver were unchanged. The six relation edits bind the new complete semantic identity and function population; the complete 5,978-byte normalizer and negative-control suffix remains byte-identical. See [the actual report](actual/ACTUAL_REPORT.json), [the source inverse](prepared/WHOLE_CURRENT_RELATION_INVERSE.json), and [the publication audit](PUBLICATION_AUDIT.json).

## Actual execution

| Step | Actual process | Result |
| --- | --- | --- |
| Materialization and AST | `1a2c3541a37-49c7-19749` | Exit 0; all eight installed files read back; two Python AST checks; complete six-edit source inverse and request/launch inverses |
| Original Adjoint diagnostic | `1a2c355ae0c-49c7-19781` | Exit 0; no timeout; complete durable stdout and stderr |

The diagnostic used **2.6410914679872803 seconds wall**, **1.952332481 seconds CPU**, and **261032 KiB maximum RSS** within the unchanged **30 CPU seconds / 60 wall seconds / 2 GiB** limits. The original start, status and stream responses for both processes are preserved in [ACTUAL_ORIGINAL_MCP_RECEIPTS.json](actual/ACTUAL_ORIGINAL_MCP_RECEIPTS.json); the actual file reads are preserved separately in [ACTUAL_COMPLETE_READBACK_MCP.json](actual/ACTUAL_COMPLETE_READBACK_MCP.json).

## Populations and exact relations

The 1115 controls comprise **1100 ordinary cases, 10 expected failures and five mutants**. The 745 complete legacy trace matches remain part of the original model. All 17 additional relation negatives passed, including changes to numeric output, expected failure transactions, original mutant results, primitive source identity and dtype-specific routing. Their complete ordered records are in [ACTUAL_ALL17_NEGATIVES.json](actual/ACTUAL_ALL17_NEGATIVES.json).

The entire current result is compared with the e09 result. Exactly five recorded fields differ: the runtime identity, the composed-spec identity, and the byte count, digest and complete source text of `normalization_cast_add_word_r46_v1`. All other fields are compared without removal. The e09 result is then compared with the historical result under the original two identity fields. The eight complete recursive scalar-body identities are also preserved. [INDEPENDENT_COMPLETE_ACTUAL_REVIEW.json](actual/INDEPENDENT_COMPLETE_ACTUAL_REVIEW.json) records these complete comparisons.

The fixed semantic runtime is **15728856 bytes / 901c73a26cd66327b16b2ca4f32d5ae9879d3f28e977ae5eb28c782777e75998**. The model receives the separately reconstructed base **15724625 bytes / 73f18c5159785ea7b6143baa3fddee42d97ec8caeb0abd1d3e315bc84e1b358f** and the complete **24829-byte** composed spec **d73d3b28d68baf1f68d15868778a6b2ab33251d2d0903a767bdb96171808f023**. Those identities and the original input rows are fixed by [REQUEST.json](prepared/REQUEST.json) and [CURRENT_ADJOINT_COMPOSED_SPEC.json](actual/CURRENT_ADJOINT_COMPOSED_SPEC.json).

## Published evidence

The publication mapping contains all **12 prepared files and 12 actual files**, totaling **1,020,496 bytes**. Every immutable Git object was read in full and checked against its byte count, SHA-256 and Git blob identity. The prepared ledger retains its original unexecuted status; the actual ledger separately records completed execution. [PUBLICATION_MAP.json](PUBLICATION_MAP.json) gives the exact file-to-blob mapping.

The result envelope preserves the original **180208-byte** zlib, whose full decoded result is **2266054 bytes / 82a19a41f70043ee564619fa51e4cda64bede47e42822c1e002e893da71c7d68**. The small relation-proof envelope preserves the original **8341-byte** zlib, whose decoded proof is **31814 bytes / da4391b7e7ad9da417dd8cee909631c1f41927926c740a4bffa08d03ca8146f9**. Both complete byte streams were previously decoded, hash-checked, checked as strict UTF-8 JSON with no duplicate keys, and independently compared. The exact 6208-byte verifier function has no added trailing newline. These are the original actual results, not another model run.

### Explicit remaining transport

The large `COMPLETE_CURRENT_SOURCE_RELATION.json.zlib` is still an exact H artifact: **7447116 bytes / 83d1ab61d50a1bf75cf4da4de294cb369b3f4e72fa735023bc181cec6ccdc597**, decoding to **32857353 bytes / b5ade20867a23b1e2ec829cf5a046bb4a3e274a6a3bf404b808b4830e945169c**. The actual diagnostic produced it, checked its complete inverse, decompressed it and read it back. This publication does not contain an independent Git transport or an additional independent download of that large source relation. Its exact path and scope are recorded in [ACTUAL_LEDGER.json](ACTUAL_LEDGER.json) and [PUBLICATION_AUDIT.json](PUBLICATION_AUDIT.json).

The 24-file increment records the complete finite diagnostic and its complete numeric result. Reproduction also needs the original model, VM, source and historical inputs listed in the frozen request.

## Qualification boundary

This diagnostic covers the original finite F32/F64 Adjoint model. It does not grant full SOURCE, original65, a native-image contract, full3043 or full PyTorch qualification. All such qualification fields remain false or null. The enclosing SOURCE must freshly execute its own original populations within **180 seconds / 2 GiB**. No old target qualification is transferred.
