# R47: preserve optional as_strided storage offsets

The HIA saved-view descriptor now preserves whether `storage_offset` was omitted/`None` or explicitly supplied. This composes with the published combined view/F64 sources. Matching-client forwarding retains that distinction; the canonical client stays unchanged.

The original saved-parameter suite is **58/58**, including the eight previously failing None-offset cases. All **144/144** original raw positive/negative queries and **54/54** separate offset queries match. The original collector checked **3,440 frames and 572 complete Owner states**, exact replay and final public-handle release. The other 50 parent observations are identical; no prior match regresses.

The original 64 compiler invocations and linker all exit zero. The 16,773,120-byte native image `45022a7b5d944600ddedc7a977bc0e4ba84822954278b13acc5b4bf376cc380d` remains within the unchanged 16MiB limit. The same-block u64 constant transformation removes 465 duplicates across 127 functions under the original independent verifier. Five objects change; the other 59 are byte-identical. Both source/client composition orders and full inverses match.

A separate unchanged original3043 run remains **139/3043**, with 5,496 differing fields, 384 value observations and 2,659 errors. All 3,043 observations are identical to the parent, with no added match or regression. The full original collector verifies 17,015 artifacts, 2,396 frozen inputs, 215,783 frames, 12,957 complete Owner reads and all 48 children clean. Its semantic exit 1 is retained.

The 176-file source package (4,915,206 bytes) reconstructs all 82 source files and both 14-file clients and reruns the original finite comparison predicates. The declared default source CLI actually exits zero under 300 seconds/2GiB, job `1a2b6c9ed86-d253-3c572`, nonce `b133c2ca935156a5c6d51c01f2e3770b`, no stdin, complete 1794/0-byte streams. The root independently reads all 176 Git blobs and recomputes all 92 directory tree identities. The new CI invokes this same bounded command; GitHub Actions completion is separate from this actual host result.

See [source command](../tools/current_runtime/owned_view_none_offset_r47_v1/README.md), [result metadata](r47-owned-view-none-offset.json), [whole final handoff](r47-owned-view-none-offset-handoff.json), [full five authorities](r47-owned-view-none-offset-authorities.json) and [upload ledger](r47-owned-view-none-offset-upload-ledger.json).

The package's frozen qualification snapshot predates the separate3043 run; this publication retains both states without rewriting old evidence. Raw Owner/object/wire trees remain externally pinned and were fully read by the actual collectors. Full SOURCE, full PyTorch, long-session and later composition qualification remain open.
