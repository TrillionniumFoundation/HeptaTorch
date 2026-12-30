# Bounded Owner source archive verification

The exact two SOURCE v5 Owner zlib relations and two actual spec files are fixed through the complete 21,530-byte original Core result. The unchanged 1,377-byte nine-field reader performs the original full reads and independent final reads. Decode uses bounded 64 KiB output pieces and checks exact length, SHA-256, Adler32, unique zlib EOF and strict UTF-8. A complete byte scanner checks JSON grammar and duplicate keys without building a document tree or converting its number lexemes. Only current_spec.whole_utf8 and its small identity fields are decoded; each extracted spec must equal the entire actual spec file.

The fresh output contains original decoded bytes, exact extracted specs, verified zlib spec copies and bounded base64 part envelopes. All outputs are independently read back. Original files and SOURCE/model qualification are unchanged.

The controller was frozen before local AST and 24 parser fixtures: six valid JSON, fifteen invalid JSON, and three invalid UTF-8 inputs all passed their expected outcomes. This local check used 5 CPU seconds and 128 MiB and read no SOURCE files. H archival execution is pending and belongs to root; its exact launch keeps 15 CPU / 30 alarm / 35 outer / 512 MiB. No model, compiler, linker or native work is run.

Full original compressed custody has already passed in ledger b201f9d7fa47f8bb74dcdf79bed311f05ec0f489, containing all 32 envelopes and 250 original read receipts. No giant V8 inflate was performed. The decoded result and extraction must still pass on the actual files before this new gate is considered complete.
