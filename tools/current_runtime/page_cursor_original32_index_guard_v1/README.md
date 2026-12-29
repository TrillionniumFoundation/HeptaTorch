# Restore the original diagnostic-index rejection

The complete original 32-control run reached control 13 after accepting the genuine positive input. That control substitutes the actual diagnostic index for a qualified SOURCE index. The diagnostic record has no `status` field. The binder attempted to read that field before checking its required index schema, producing `KeyError` instead of the original control's intended rejection.

The 53,906-byte binder now performs its existing 287-byte schema/flags/counts/limits guard before reading `status`. This is one reorder inside one 1,027-byte block. Every predicate, error message and all other functions remain byte-identical. The whole before/after bodies and exact forward/reverse edit are included.

Actual targeted run `1a2c32ba395-49c7-1921c` succeeded with 866 stdout bytes, no stderr and complete durable EOF records. It checks both original and new guards on the complete genuine input, reproduces the original control-13 `KeyError`, verifies the new original `ValueError` predicate, and compares all 33 prior negative outcomes without changing any expected rejection.

Root independently read every artifact, replayed the complete text inverse, checked that the same original guard alone moved, decoded all 1,597,580 bytes of the proof, compared all 33 original/new outcomes, and verified the original launch and terminal stdout/stderr bytes.

This run is the focused guard regression. The unchanged full 32-control plan must still run from its beginning using the propagated binder identity. It does not confer current R54 SOURCE, native, or full PyTorch qualification.
