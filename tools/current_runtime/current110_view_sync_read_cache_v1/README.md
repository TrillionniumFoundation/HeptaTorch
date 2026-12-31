# View synchronization: reuse stable reads within a descriptor page

This changes the actual HIA `to_view_sync_requires` implementation in `scan3920v1_25`. The complete original body is 2793 bytes / `07bd436c18f9a559c0060aeb8637793692e4ce7144ca3223a12cb53c9d754a5c`; the candidate is 3684 bytes / `df0c9f4201d32fd4872eca15ed30f2f4399f62275f7b8b37c35c991b4352b80f`. All 4470 original function names, signatures, effects and call targets remain unchanged. The canonical source preparation changes the aggregate, this provider and its manifest, leaving the other 107 of 110 physical source/client members byte-identical.

## Implementation and mutation boundary

The original function reloads `next_node` and the descriptor page pointer on every descriptor. It then checks the active word at offset 304 and, for active descriptors, the view word at offset 664. Only an active view enters the original base validation and requires-grad synchronization suffix.

The new loop retains the previously read limit and logical descriptor pointer while it examines consecutive inactive or non-view descriptors in the same page. These paths call only the complete original read-only address closure and contain no writes. An already-successful repeated header or page-table read therefore cannot change or newly trap. The next logical descriptor address is the same wrapping u64 expression as the original `dptr` calculation. Every page boundary returns to original block `b1` and rereads the limit and page.

Every active view enters the complete original suffix starting at block `b6`. That suffix is byte-identical, including the original `to_view_base_node` validation, refusal/error handling, all requires-grad decisions, ordered byte writes, and the jump through `b14` to `b1`. The cached values are not carried into that suffix. Any successful mutation therefore starts the next iteration with fresh original reads. The optimization introduces no private Owner field, allocation, persistent cache, helper function, population cutoff or altered refusal policy. It still scans all descriptors.

## Complete source-model execution

The final source model executed all 205 complete original transitive HIA bodies with only this one body replaced. All 137 cases passed, including 44 first-trap outcomes and 24 cases with writes. The actual original base-view helper was called 29 times. Coverage includes short headers and words, page-table extents, inactive and active non-view histories, page transitions, discontiguous and tagged pages, wrapping addresses, original refusal paths, the actual original view-387 Owner, and previously retained native high-water Owners.

All 2,240,784 old/new memory events are retained, including complete ordered loads, stores, old/new byte values, first failing access and partial-write prefixes. The fixed 12-byte record encoding is reversible record by record. All input and output Owner images are also retained completely. The independent reader reconstructed every case's complete output from its original memory-event stream and checked the new stream against the ordered original stream. Five actually mutated HIA candidates were rejected: stride, page mask, inclusive bound, skipping the active view, and premature success.

For the retained actual 2048-descriptor Owner used as a source-model input, `dptr` calls fell from 2048 to 9, `getw` calls from 6149 to 2070, and executed HIA instructions from 1,121,501 to 595,375. These are complete source-model instruction/call counts, not native cycle measurements or an original3043 performance projection.

The complete proof is 4,499,345 decoded bytes / `1adfa8d2bc42092713212ddfedac09621bf564a0454ae922f0a6e7d6eb101e87`, stored as gzip 1,946,590 bytes / `77d449878b7d4b1d88db96fa47d8128712004feb1a420a2d2f277f4971075694`. The final actual model completed in 57.41005219 seconds under the unchanged 60 CPU-second, 90 wall-second and 1 GiB limits.

## Actual native diagnostic

The recovered build reads all 64 complete original objects from the fully retained v10 linker request, verifies every original object against its actual report, recompiles provider 25 and relinks all 64. The other 63 objects are reused exactly. Both native tools exited zero with complete EOF and empty stderr. The candidate image is 16,773,120 bytes / `7921a91ac3bd61516f6ad12a9d1030dcdacd832711540bdd3470dc5c61ab9b55`, leaving 4096 bytes under the unchanged 16 MiB image cap. The original 14 source, object, linker, image and stack limits are unchanged. This is a two-tool diagnostic, not a fresh65 qualification.

Both fresh native sessions used the original full v9 archive and original controller checks: 11,812 unfiltered original frames, 384 repeated original inspections, all 140 complete archived Owner equality checks and all 24 original injected boundary controls. Each produced exactly 12,220 frames and exited zero with clean EOF and empty stderr. Every request, response and event byte is equal between the two sessions. All 280 complete actual Owner snapshots are retained and were separately decoded and compared byte-for-byte with each other and all 140 original archived Owners. The complete boundary reports, including every byte delta and rollback, are identical.

The original v10 pair member measured 39.640079339 wall seconds and 21.278452 child CPU seconds. The candidate measured 60.579758462 wall seconds and 24.680993 child CPU seconds. This complete measured pair did not show an end-to-end speedup. The 424-descriptor 128-repeat action-2 and action-3 medians improved, while query-6 and complete-prefix results were mixed. Every individual retained controller measurement is preserved. No cause is asserted from this single pair and no extrapolation to the full original3043 budget is made.

## Custody and retained failures

The six stage envelopes preserve 329 complete logical files: all three full source before/after inverses, source preparation, the full model proof, actual compiler/linker inputs and outputs, the complete native images, both complete raw wire trees, all 280 actual Owner images, and earlier model failures. Every JSON transport part was Git-frozen and fully read back. The independent complete reader passed in 9.17981526 seconds and checked all 329 logical files, the complete110 source relationship, all model memory events, all 12,220 native frames per session, all original Owner bytes, and all 24 boundary results.

An executor reset interrupted the first native-build collection before its outcome was received. That attempt remains unknown; it is not counted as a success. The subsequent actual build completed successfully, but its outer process exited 1 while copying an already-complete report into a full `/workspace`. The empty initial copy and collection failure are retained separately; the complete original report was copied and Git-frozen without rerunning the compiler or linker.

Three non-passing model attempts are retained: a parser assumption rejected an original two-result call before any model case; full indented JSON construction hit the original 1 GiB limit; streaming JSON encoding reached the original 90-second wall limit. The final record-wise lossless event encoding resolved serialization cost while retaining every case, original body, memory event, mutant and resource limit. The partial earlier proof is explicitly preserved as incomplete.

Fresh65, machine64 acceptance, both original3043 clients and canonical adoption remain unbound for this independent candidate. The next formal combination is `so_uget + view read cache + v10 Owner`, with the original 3043 population, 1200-second worker limit, 4 GiB memory limit and all 14 machine/source limits preserved. The independent so_uput candidate is not part of this package.
