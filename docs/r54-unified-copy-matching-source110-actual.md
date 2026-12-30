# Actual unified matching / copy-phase64 source materialization

The merged 199,374-byte client is now installed with the physical copy-phase64 HIA source, preserving all 110 indexed source members. Actual H job `1a2c770ec68-49c7-23a3d` exited 0 with complete 639-byte stdout and empty stderr.

The materializer reads 115 fixed inputs three times (345 full reads), verifies stable physical versions and complete closed input membership, checks all 120 payload outputs before creation, reads back every output, and publishes the 123-file result atomically. All 120 actual output identities match the frozen preparation. Exactly the `_tensor.py` member changes from the numeric parent; the other 109 members remain byte-identical. All 17 original helper bodies, original 14 limits and the full source population are retained.

Current source counts remain 4,470 functions, 44,359 blocks, 211,317 instructions, 26,477 external calls and 64 compilation units. The client identity is `05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd`; the physical HIA runtime is `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755`.

The root independently replays the complete six-step materializer source inverse and the request/client-manifest JSON-path inverses. Actual source index, origin index, path map and complete derivation were read back in full and equal their frozen prepared bytes. The original materializer limits stay CPU 15 seconds, alarm 30 seconds, outer 35 seconds, address-space 256 MiB and nice 19. Preparation includes the real positive filesystem publication, repeat-destination refusal, changed/extra input refusals and the postwrite reread-change case that preserves staging.

The complete actual report is 447,994 bytes, SHA-256 `33aeeea3ac03857b66c253c7552cf0115148ec160fb11efc9970dc48d263db17`. It records source preparation only. Unified Core, Owner134, CLIENT, Query, full SOURCE admission and native numerical acceptance must bind this endpoint to their own actual executions; previous matching-only and numeric-only results are not imported as a unified qualification.
