# Explicit count_nonzero recovery predecessor

The original recovered files, including project.py, qualify.py, source-contract.json, count.hepta, command.hepta, parser-transition.json and lifecycle.py, are unchanged. Their README and original hashes continue to describe source recovery only.

The newly implemented command136 wrapper has a different SHA256 from the unavailable historical wrapper. project_recovered.py therefore reads a separate source-contract.recovery.json. The profile pins the new wrapper exactly and preserves all original count kernel, parser transition and reused primitive hashes. It is an explicit predecessor variant, not a relaxation of the historical contract.

qualify_recovered.py verifies the exact original qualify.py hash and imports its unchanged run_cases and controls functions. It runs the same locked Torch provenance observer, actual native frame transport, numerical matrix, descriptor/storage/version checks and intermediate reclamation checks. Only the source-projector entry and the provenance report identify the new predecessor. The original qualifier and its assertions are not edited.

The six-function verify_existing_logical/source-contract.json is newly constructed from retained function hashes. The unavailable old contract's full-file hash is recorded as historical metadata only. New native execution is required. No old1064 or3648 PASS is credited to these new files.

Initial status: SOURCE_CONSTRUCTED_NATIVE_NOT_RERUN.
