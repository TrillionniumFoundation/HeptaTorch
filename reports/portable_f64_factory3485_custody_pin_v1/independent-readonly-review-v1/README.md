# Independent finite review of custody pin reuse

The exact three-file producer at `028f45a1abc691d1b98f9dd5fccb745049dce984` has no definite blocker in the reviewed fixed-function, ordinary-JSON domain. This is a source review and an executed AST/whole-byte analysis. It is not a full reader run or a performance qualification.

The independent analysis reconstructs the 10,090-byte candidate (`1e6e5011ad94bb2df986ecf8f7dfe27ced397c303d35d31a3b2c4a595b680803`), reverses every complete literal span to the fixed 10,024-byte basis, and confirms that only `read` changes among the 12 ordered top-level functions. All 11 other complete functions remain byte-identical. The complete input pins and direct call-site census are in `static-analysis.json`.

## Equivalence boundary

The first expected-pin comparison retains its evaluation order and type short circuit. The no-expected path retains the final hash after the mode check. On successful expected comparison, the return dictionary copies the cached fields; it does not expose the mutable cached dictionary. No data is cached across read calls.

This reasoning assumes the exact unchanged `pin` and `same` helpers, ordinary dictionaries supplied by the reviewed JSON/constant paths, and normal deterministic hashing. It does not assert universal behavior under executable custom mappings, monkeypatched hashing, reflection, or a resource failure occurring only in the removed redundant hash. `review.json` records that boundary and the finite direct-caller scope explicitly.

## What ran

`analyze.py` ran once with Python `-I -S -B`, exited zero, and wrote the complete 11,870-byte `static-analysis.json`. It parses source and literal bytes only; none of the reviewed modules or readers was imported or invoked. `execution.json` preserves the actual execution result. The build agent's reported 33 positive, 29 read-rejection and 4 source-rejection controls were not rerun here.

The five original files are identified by immutable Git commit, path, complete byte count, SHA256 and Git blob SHA1 in `review.json`. Reproduce the static analysis by placing those exact originals under their recorded short names in a fresh directory and running `analyze.py --sources ABSOLUTE_DIRECTORY --output FRESH_REPORT`.

No existing source, integration deployment, cold output or profile was changed. No compiler, native workload, Torch computation, pair or original acceptance gate ran for this review.
