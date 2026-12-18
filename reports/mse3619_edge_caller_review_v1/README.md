# MSE two-edge caller review

This package provides the minimal caller repair for the dedicated MSE node after the two contribution hooks in commit597a9dcebc728676e550038e8c9af1f9d0dcd0e1.

Only the two call names in mse3608_backward change: m39 calls incoming_gadd_first and m40 calls incoming_gadd_second. Their argument ABI is identical to gadd. The complete old3049-byte function is retained, the new3080-byte function is supplied, and whole-inverse.json records both exact full-line edits and both source identities.

The original gadd searches by parent identity. With x==y, both calls hit edge0 and edge1 remains unwritten. The explicit functions use edge0 and edge1, while preserving the two real graph edges and their original lifecycle. Disabled edges still return without error. Broadcast reduction still uses the original accumulation path. Dense transposed contribution construction physically scatters the scratch values using the original incoming_address function; the patch does not fabricate gradient metadata.

Primary source validation completed with exit0. It checked the exact parent, full body and parent inverse, strict whole-source parser, complete call ABI/DAG, the changed function's source/SSA rules and all3618 unchanged function bodies. The complete invoked source-review script, three original checker inputs, original stdout and terminal receipt accompany this package.

The support gzip has one complete JSON member with every captured function body, per-body pins, whole raw SHA, CRC/EOF and full byte equality. Scope is source-only: no compiler, linker, native process, Torch or reference was run. Original192 and complete lifetime/rollback qualification remain pending the Root integrated candidate.

The source identities and actual local artifact paths are recorded in source-inputs.json. actual-source-review.py records the executed fixed-path invocation; whole-inverse.json is the portable complete transformation contract.
