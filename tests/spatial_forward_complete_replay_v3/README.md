# Complete spatial344 replay correction

The exact2504 v2 native execution passed all 344 original spatial cases and 347
sessions. Its subsequent independent reader failed with
`KeyError('reference_custody')`: the original spatial native report does not
serialize that convenience field. Its original reference producer and complete
raw custody inputs do retain the necessary evidence.

This separately versioned reader preserves the whole original v2 reader and a
counted, reversible five-site correction. It uses the unchanged original
reference reader to recompute all eleven provenance checks, verifies the exact
original native/reference identities, retains the entire reconstructed custody
proof, and runs every original numeric, gradient, packet, Owner, OOM/recovery
and whole-record replay predicate. It also repeats the complete actual paired
build read at the end. It launches neither native code nor Torch.

The original native records, failed pure report, failed suite report, actual
reference parent, population and numerical predicates remain unchanged. A
successful later replay is a new report, not a replacement of either failure.
This source publication does not itself claim successful replay or full
PyTorch compatibility. The exact current executable is fixed by the v2
admission package. Use the original v2 spatial admission-config and native
records with a fresh output directory.
