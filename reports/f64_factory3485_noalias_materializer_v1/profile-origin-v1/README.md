# Recorded physical profile origin

This increment fixes an actual preparation incompatibility: c1ec loads the fixed profile from the integration repository, while the original admission records the producer files at the separate component repository. A new copy cannot reproduce the old physical input mapping.

The entire original profile is unchanged: 28,576 bytes, SHA-256 882251cd128b73bd6ec606b8411da747f6bdff1660dd7b9c1a71d1ffc71a1597.

The preparer first binds the integration copy and captures all materializer source-copy paths under ROOT. After reading the caller-pinned admission, it selects exactly one original producer path from the profile's complete physical input records. That record must equal the admission's matching complete record. The unchanged Inputs reader checks actual length, SHA, mode and all seven physical fields. Both full sources must be byte-identical and stable. The original producer is then loaded at its recorded path.

The original admit_pair invocation, full profile equality and replay-hash equality statements remain byte-for-byte unchanged. The source-copy paths captured earlier are not replaced with external paths. Original external files remain physical evidence and are never rewritten to new inode identities. Missing, stale, ambiguous or changed records fail.

## Actual source checks

Four preparation edits reverse to the full c1ec preparer. Two generator edits reverse to the full c1ec generator. All other function bodies and all original admission predicates are retained. The actual derive_prepare_execution, derive_profile_interface and derive_generator_bridge functions reproduced the expected complete files against the fixed source projection.

The current controls use the unchanged profile Inputs class with real small filesystem fixtures. Three accepted source layouts and 25 rejection cases passed, including a same-byte replacement inode, changed modes/timestamps, symlinks/hardlinks, missing/ambiguous roles, record mismatches, wrong source bytes and wrong loader location. These are explicitly selector projections, not actual cold admissions. No admit_pair, binding reader, compiler, HIA, native or Torch call occurred.

V1's proof metadata included an ambiguity because the original generator contains two source_paths definitions. The first occurrence was unchanged and the last changed. V1 and its executed source are retained; V2 excludes every changed name from the unchanged-name set and reruns the controls. The production files did not change for that metadata correction.

## Complete deployment inventory

The new manifest has 500 entries: 494 unchanged original rows, two changed production files and four additions. Both complete changed originals are retained under basis/profile-origin-c1ec. The old 475-input manifest is unchanged.

This is a deployment specification, not a claim of physical 500-file recovery. Actual original 206/221 preparation, all33 source gates, the real two-build admission and original35 numerical qualification remain pending. No old qualification transfers. A future profile change needs an explicit new full-source derivation and fixed pin; this selector still accepts only the original 36bf implementation.
