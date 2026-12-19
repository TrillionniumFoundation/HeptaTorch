# Portable literal-Owner source regression

This directory contains a filesystem adapter for the exact six immutable inputs of the completed V3 regression. The input set is four whole HIA parts, the complete V3 preparation JSON, and the original execution wrapper. The preparation already contains the exact 24,281-byte runner, 23,247-byte candidate Owner, 13,638-byte Owner interpreter, original 7,993-byte numeric engine, fixture, source parser, capture, byte-delta, and final empty-Owner reader. There are no third-party runtime dependencies. The adapter uses only Node standard modules fs/promises, path, and crypto.

## Invocation

    node run.cjs --input-root ./inputs --output /absolute/path/to/new-result-directory

Run from this directory or supply the correct input path. Both arguments are required. The output directory must not exist and must be separate from the six input files. No resume argument exists. Every invocation starts through the original wrapper and original public constructors from an empty Owner. Do not use a captured Owner as input. No execution is requested for the already completed regression.

## Exact input and output handling

The driver embeds all six file identities, refuses symlink or wrong-sized input files, reads every source part completely, checks UTF-8 roundtrip and SHA-256, and cross-checks the original identity function. The original wrapper still parses all 3,438 functions, verifies the append-only original 3,434-function prefix, and applies the same runner/Owner/engine instruction limits. None of these six source inputs are rewritten by the adapter.

Checkpoint storage is the only execution-hook adaptation: complete raw UTF-8 strings are saved as content-addressed files. ASCII parts use the original 3,000,000-character bound; other text uses the original 900,000-character bound without splitting a surrogate pair. Every file is written to a new temporary file, fsynced, exclusively linked into objects, and completely read back. Existing same-hash objects require exact byte equality. The ordered index covers every byte and pins the complete raw string. The output directory and its io-journal.jsonl form the local archive; preserving the entire directory preserves the START, all checkpoints, final result, and adapter failures. A failed write is not retried silently. Local paths explicitly state published_to_git=false and are not presented as GitHub blobs.

The driver records the actual Node version and platform at a future invocation. This package was only parsed and reviewed as source in hosted JavaScript. Node, filesystem calls, HIA, native machine code, Python, and Torch have not been executed for this adapter. No portable execution result is being claimed. The separate completed hosted source regression is pinned by final index 5ffefa23368aaeb5bff5241f8bb7212e63c5216d; its actual source status does not certify this filesystem adapter.

## Preserved qualification boundaries

The finite hosted result covers freed-root retained-gradient error commits, one real internal capacity retry, and complete normal cleanup. Host allocation failure was not injected or observed. Downstream Version-failure semantics remain open. Bool3435 and ordinary57 composition remain separate. A future portable run is still source interpretation; it is not native/Torch acceptance.
