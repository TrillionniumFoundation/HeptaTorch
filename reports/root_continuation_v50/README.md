# Native branch24 and complete replay

The exact source `2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8` and ELF `669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73` passed all 24 shared-parent Half/BFloat16 branch cases. This is a source-specific extension of the earlier clone/view tests.

The matrix uses dtypes 5 and 6, ranks 5 and 64, three shared-parent topologies, and both release orders. Every case keeps two terminals, runs four backwards with gradient clearing and rebinding, retains older gradients, and checks complete descriptors and all Owner populations through final reclamation. The actual run recorded 2,160 protocol frames and 5,424 complete Owner observations.

The independent replay re-executed every original numerical, ownership, and lifetime predicate from recorded frames. All 24 cases and their 67 files per case matched the original bytes and modes. Its earliest audit observed zero process creation and zero Torch imports. The supervised native and replay commands both exited 0 with complete stdout and stderr.

## Preserved failures and exact repair

The original desktop v11 request remains UNKNOWN and was not replayed. The first cloud launcher failed before its native child; its record is retained. A diagnostic later created five bytecode files in the source directory, so the first replay rejected the all-and-only source population. Their bytes and the failure are retained; a separate pristine copy retains the entire original 38-file source population. A second replay rejected an in-memory dictionary with integer keys when compared with the original JSON string-key representation. The successor canonicalizes only this comparison through the producer's original JSON serializer. The complete inverse to the original reader is checked; every original calculation and every full-file byte/mode comparison remains.

## Evidence boundaries

The source, small actual supervisor records, complete streams, failure records and replay source are included here. The complete raw 1,618 native files, 1,245,394-byte native report, and 1,896,979-byte replay report still require archive recovery from the offline cloud workspace. Their recorded identities are in the checkpoint. No complete raw archive or PyTorch reference comparison is claimed by this increment.

The full rewrite remains HOLD: 0/2,590 complete declarations, 0/688 derivative entries and 0/17 subsystems. Function counts identify an emitted source only.
