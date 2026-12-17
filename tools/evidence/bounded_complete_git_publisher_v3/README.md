# Complete-file Git batches

This publisher verifies every whole prepared file by byte count, SHA-256 and Git blob identity. It publishes at most 4 MiB of complete input files per ordinary non-forced commit by default, with a fresh main parent and complete tree-scope checks for every batch. Larger single metadata files remain whole. Untouched paths, modes, types and object identities must match the original parent. Only observed concurrent-main rejections permit a retry; network and policy failures stop with the complete actual child records retained.

The immutable command checkpoints form a hash-linked sequence, so preservation size grows linearly. The final report claims a complete packet only after every desired file is observed in the current remote main tree. A partially published packet is explicitly reported as partial.

The original process supervisor is byte-for-byte pinned and its real call signature is bound before each call. A local actual Git test removed one inherited blob, constructed a new tree without a lazy fetch, and rejected deletion, mode change and unexpected new-body substitution. The local tool terminal and whole tested source identity are preserved separately. The local test did not use a network or modify a remote reference. Actual remote publication remains a separate result.
