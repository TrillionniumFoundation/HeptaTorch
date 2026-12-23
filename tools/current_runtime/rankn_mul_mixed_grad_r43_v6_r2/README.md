# V6 captured-epoch multiplication and graph lifetime

This candidate closes the mixed-gradient and rebased-view lifetime defects exercised by the fixed V4/V5 cases. Its HIA runtime and native executable are frozen. The original failing generations remain in commit 89c8c07e2972fabc0ae3d6023eac066c44efcf5a and in the included source/history archive.

## Native change

Multiplication records each active operand's captured epoch. Propagation distinguishes a node and epoch pair, preserves the original graph of an already-created multiplication, and captures retained gradients only for the current view generation. Querying a lazily refreshed view can construct its current graph without redirecting an older multiplication to that graph. The graph audit checks parent order against the captured edge for the explicit rank-5-to-64 F64 multiplication and view domains, preserving the previous order rule for other domains.

The last V5-to-V6 correction is one call in graph_audit plus the 5,006-byte r43_graph_parent_order helper. It checks physical parent identity, active edge, live parent and birth(parent) <= captured < birth(consumer), with captured <= current_epoch(parent) <= clock. It preserves the reference-count scratch fields used by the audit. Complete object validation precedes the graph census. The complete cumulative V30-to-V6 transformation preserves every original function signature and has an exact whole-source inverse.

## Fixed products

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Native executable | 15,155,200 | 272ce54e345e89822bc65c7c3ce32d105e2325376cffaf3f02ca54adc4beef1f |
| HIA runtime | 13,236,523 | 412ac134590654d94146f7a7f6c908cb1ed5f1704ba0a5b54a723295b51c1c5b |
| Manifest | 8,174 | eb5a82a33daeda007ce5380044f0e7ad0c2d1cea239031e8108970f2fdda0490 |

The runtime has 3,983 functions, 184,939 instructions and 32,465 external calls in 43 compilation units. The original 32,768 external-call limit leaves 303 entries. The complete 47-file source/static round trip, independent 44-stream cold-product inspection and full product archives are included. Source-only owner and rejection-control reasoning is recorded separately from native executions.

## Same-image results in this delivery

| Fixed group | Semantic result | Lifecycle and raw replay |
| --- | --- | --- |
| Mixed-gradient multiplication | 16/16 | 16/16 each |
| Numerical edge cases | 32/32 | 32/32 each |
| Lazy rebase | 2/2 | 2/2 each |
| Owning-root rebase | 4/4 | 4/4 each |
| Owning-root history | 4/4 | 4/4 each; 24 backwards across two rebases and three graph generations |
| Original Node20 | 16/20 | 20/20 each; four hidden-base construction differences retained |
| Original layout/error/graph/distinct/adoption/strided-seed groups | 62/62 | 62/62 each |
| Original query and no-grad groups | 36/36 | 36/36 each |
| Legacy numerical regression | 2,130 passed | Complete run contains 2,134 raw transports and 194,354 frames |
| Original legacy protocol controls | 14/14 | Included in the same complete legacy run |

The six frontend groups total 74/78 semantic passes and 78/78 lifecycle/replay passes. Original numerical references and observers are unchanged. The original seven compatibility groups retain twelve historical refusal differences (six self-multiply and six leaf cases), with the same per-case classifications as V30. Their full unsuccessful reports are included. These are not converted into successful original tests. Newer positive distinct/strided and no-grad coverage is reported separately.

The root's current-public10 and Mul5 ABI checks on this image are tracked in a separate delivery. Repeated query/no-grad checks must not be counted as independent cases. The original 1,175-case qualification, original seed18 qualification and remaining source/default-promotion checks are separate work and are not inferred from these results.

## Delivery and reproduction

- generate.py and the fixed original applier produce the exact 47 source files from the pinned V30 basis. Full inputs, exact transforms, function ownership moves and the static package are retained.
- evidence/source-static-history.tar.xz retains the full source inputs/outputs, static round trip, failure history and owner reasoning. evidence/cold-products.tar.xz retains the actual native products, fixed tools and independent cold audit.
- The original seven, 62-case, public36 and legacy archives contain complete raw output, process records and original reports. Every selected member was reread and compared by complete bytes and mode, with source physical identities rechecked.
- artifacts/current_runtime/rankn_rebase_history_r43_v1/v6-complete includes a safe restorer, full member manifest and actual restoration comparison for the six frontend groups. Its frozen original reference dependency is the previously published V4/V5 complete archive.
- evidence/H_PROCESS_RECEIPTS.json records the root's terminal-state readback for the cold build and archive operations.

This is a qualified candidate increment. This commit does not promote the default runtime or assert that the full PyTorch rewrite and all remaining source gates are complete.
