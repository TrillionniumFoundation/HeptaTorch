# F64 internal axis-seed view lifetime repair

This package changes one complete HIA function: f64axis_seed_expand_v1.
The independent source has 4,066 functions in 43 units. Its image is
80627fbf20f46dbe3ef1d8c3024eaf7efb5db5c941fe8f51b728b280b181ae29.

## Observed defect and ownership contract

The original group44 worker calls loss.backward() without a user seed.
Its actual frame 22 is opcode 57 with a zero gradient capability. The native
axis-reduction VJP creates an internal broadcast view through
rankn_make_descriptor, which calls publish_tensor. That left the new
view's descriptor word 200 at public 1. The generic finish_command only
revokes temporary public 2 ownership, and graph_collect_since correctly
preserves real public 1 objects. Consequently the unused view kept its scalar
seed root and their Storage/Version alive.

On the unchanged old image 42545, all 44 exact Torch semantic dictionaries and
wire replays passed while all 44 final lifetime checks failed. The first
final complete owner had counts [2,2,1,0,0,1,0,0], with view 5 retaining root 4.
The original failed traces and reports are retained in the evidence archive.

The repair marks only the newly constructed, fully validated internal
broadcast view as temporary public 2 before returning it. It preserves the
complete geometry/Storage/Version checks, root retain, numerical operations,
DAG scheduler, Saved checks and generic release implementations. It does not
eagerly release a gradient that may still be queued or adopted by a leaf.
The existing multizero2831_stage_allocate uses the same temporary2 contract.

## Exact validation

* One whole function changes; the other 4,065 bodies are byte-identical.
* 47 source/tool files forward and 47 reverse are actually reconstructed,
  with full bytes and modes compared and input nine-field identities checked.
* All 4,094 core/support functions pass typed SSA/CFG/ABI checks.
* The fixed 14 limits are unchanged. All 43 compiler processes and the linker
  succeed with complete stdout/stderr. Objects are not reused.
* Actual ELF external relocations change 29351 to 29353 (+2).
* Original group44, protocol43 and protocol16 observers run unchanged:
  all 103 cases pass. The 44 retain exact Torch semantic, lifetime, read-only
  Node-query and complete wire replay checks.
* Independent postcheck rehashes 206 raw sessions / 5370 frames and 777 full
  compressed owner snapshots, totaling 339455760 decompressed bytes.
  The first final census is exactly [0,1,0,0,0,1,0,0] with no live descriptors.

No Torch reference was regenerated. The separate frozen 4,073-function
Copy-owned/Saved/Clone source is not this tested image. Its later composition
requires a new cold build and regressions. This package does not promote
the repository default or claim a complete PyTorch rewrite.

## Reproduction and recorded evidence

Use Python -I -S -B apply.py --basis ABS4066 --output FRESH.
The --reverse option performs the inverse. Seven static files contain the
complete old/new body and unit layouts. Recorded producer files retain
original absolute experiment paths; the public applier does not need them.

evidence/group103-lifetime-r2.tar.xz contains full old failure and new
success observations, requests, responses, owners, replays, process receipts,
cold reports, static proofs and input identities. Reconstructable source
copies, native objects and executables have exact bytes/SHA and reasons in
the excluded index. Every archived member is reread and verified.

Three supplemental orchestration failures are retained: first generator's
incorrect source-root argument, a relocation reader's order-dependent delta
label, and an empty-descriptor dictionary initially treated as a list by
the supplemental postcheck. Original code/stderr and explicit corrections
are preserved. Native code, original 103 observers, references and acceptance
expectations were not altered to hide those orchestration failures.
