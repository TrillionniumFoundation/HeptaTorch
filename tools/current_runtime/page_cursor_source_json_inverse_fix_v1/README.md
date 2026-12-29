# Complete page-cursor inverse JSON comparison repair

The actual SOURCE v4 outer verifier rejected a fully reconstructed inverse because three changed-member pairs were Python tuples while the persisted JSON held lists. This change compares both complete inverse objects through the existing canonical JSON encoder. No fields or array order are discarded; every other byte of the original verifier function is retained.

The actual isolated diagnostic reproduced the original AssertionError, called the complete original inverse helper, read all 110 source members, and recomputed all 12 original edits. The resulting objects differ only at the three tuple/list type paths. All 249 full-object negative controls were rejected. All 134 input entities were reread unchanged. The complete original comparison objects, typed paths, input records, controller, exact one-edit inverse, and original process receipts are included.

This diagnostic executed neither SOURCE nor models, the HIA parser, a compiler, nor a native runtime. Fresh SOURCE execution uses the separate v5 stage and remains a separate gate.
