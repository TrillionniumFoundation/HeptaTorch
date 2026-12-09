# Descriptor-page cleanup: explicit Threshold observer successor

This portion publishes complete source files, complete selected reports, and terminal receipts for the descriptor-page boundary witness and the explicit successor for two empty high-offset Threshold controls. It does not claim a completed full 9680-case qualification or a published complete raw archive.

## Preserved failure and correction

The original formal run 1a2581d94cd-e37d-1eb1e remains failed. The first empty-view successor full run 1a258e47a33-e37d-1ff22 also remains failed: it completed 9680 numerical records and 131 original controls before the additional tail whole-dictionary comparison failed. The unexecuted remainder receives no qualification credit.

That second failure was a concrete descriptor-page accounting mistake in the new observer. The native descriptor high-water mark grew from 43006 to 43016, and pages from 168 to 169. Exactly one page-support Storage row and one page-support Legacy row were added. All preexisting live support rows and every byte of the previously allocated descriptor prefix [0,43006) were unchanged. Formerly unused slots 43006 and 43007 in the last old page were legitimately allocated and released; the evidence does not claim that every byte of all 168 old pages remained unchanged. Both final public releases succeeded and no valid user descriptor remained.

The successor retains the original lifecycle assert_results(...,0) and checks all eight live tables. Old page bindings, complete old support rows, and the previously allocated descriptor prefix must be byte-identical. Newly allocated descriptors must be invalid after release; old-page unused suffixes remain unchanged and new-page unused suffixes are zero. Only exactly bound page-support Storage/Legacy rows may remain live. Extra non-page Storage or Version rows are rejected.

This observer successor changes no HIA runtime source. Actual source is 3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9 and ELF is cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c. The earlier empty-view publication retains the two cold builds.

## Completed native work and independent readback

- Boundary witness: 255 public creates, 255 successful releases, 516 native frames, a real 256-to-257 descriptor boundary crossing, and ten offline-corrupted owner examples rejected. Its independent reader checked the entire native envelope, 511 owner captures containing 357201264 decoded bytes, all 255 cleanup transitions, all ten negative examples, and 25 source snapshots.
- Empty Threshold tail: two control positions retain 19 forwards, 27 backwards, two Saved-version refusals, eight stale-handle refusals, and 19 successful output releases. A tail-only preamble makes 252 legal empty creates/releases and moves the high-water mark from 2 to 254, forcing the tail across a page boundary. The preamble is not inserted into the full 9680 matrix.
- The independent tail reader checked the complete 975-frame main envelope, 468 tail frames, 158 tail owners containing 110445792 decoded bytes, 141 physical tensor checks, 120 actual fixed-Torch reference files, all four tail cleanup transitions, 504 prewarm frames and 505 prewarm owners, and 393 source snapshots. Three main frames outside the two capture windows remain part of the complete envelope.

The v2 tail restores its entire predecessor by reversing eight explicit edits. The wrapper restores its entire predecessor through seven edits. The original 50794-byte Threshold observer stays SHA256 22aeebaae46e595a7a15e1d0e42928bc37dfe1cb9be3af70bfd747c25d88a7fd; all 9680 fixtures and assertions outside the two explicitly replaced slots are unchanged. The old failed helper/wrapper files are included alongside their successors.

## Scope and reproduction

These are complete selected reports, not substitutes for raw streams. Full raw directories remain under /home/qq/heptatorch-cbbf7222-20261208/: threshold-descriptor-page-boundary-v1, threshold-empty-successor-tail-v2, their readback directories, and preserved threshold-empty-successor-full-v1. This portion does not upload their complete raw archive. Public terminal summaries omit only the internal launch nonce. Numerical sources, reports, and captures were not redacted.

For the boundary raw directory, validation/descriptor_page_boundary_readback.py requires --directory, --metadata, --build-directory, --expected-job-id, --expected-report-sha256, and a new --output directory. The native job is 1a25931c8e5-e37d-20867 and report SHA256 is 3a55886b13836d0bdd58850422a1c2cf81d042308f00a211609accac1ab8117b.

For the tail raw directory, validation/threshold_tail_readback_v2.py takes those same arguments. The native job is 1a25935f131-e37d-2091b and successor report SHA256 is bb8fe52afa96300afafc3da7eaae941b872022ed05bdf3b7067b5b2298bdf86f. It binds the actual source/native identities and requires the actual driver process/metadata schema. A different outer runner requires an explicit metadata adapter and its own native source-admission proof.

The separate full-v2 native job 1a2593c76d0-e37d-20a20 had already begun the complete original 9680 matrix when this portion was prepared. Its completion requires its actual terminal and full readback; this portion grants no PASS in advance. A later canonical972 run likewise requires its own actual image and numerical execution.
