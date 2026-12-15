# Complete Sum32 archive transport verification

This source-only addition prepares full evidence preservation for the original 32-case Sum32 execution. It does not change the HIA runtime, the frozen original SumCase, its 626-event reference, the current seven-file Sum32 qualification producer, or any numeric/Owner/transport predicate.

The original repository archiver `tools/archive_evidence.py` is used unchanged: Git blob `4419019b27ec187040e0252e89b864539e2b5a37`, whole SHA-256 `5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796`. The new verifier reads every tar member and every physical selected input, requires equal complete member censuses, checks all bytes, modes, ownership and link metadata, and rechecks the entire archive and manifest afterward. It does not run native arithmetic or manufacture a qualification result.

The 6,167-byte verifier has SHA-256 `f6cbd2de000abb7fd415ee7e4fbcdecf29d0c81d4fbc500bd7a5b67668ae059c`. Staging and full AST parsing completed in actual job `1a2790051c4-10ced-1ce5f`, exit 0. Actual independent transport controls in job `1a2790148f1-10ced-1ce71` completed with exit 0 and full stream EOF. The positive fixture preserved a binary payload, an empty directory, a hardlink and a symbolic link. The deliberate added-file fixture was rejected by the full physical census check with exit 1; its exact stderr is retained.

Sum32 numeric execution is still in progress at this commit. This report claims only the archive verifier's transport controls; the complete Sum32 qualification and actual native archive require their separate completed receipts.
