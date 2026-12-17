# Complete original failed job logs

This receiver reads the complete original logs of two fixed failed HeptaTorch jobs. It preserves their original failed status and does not rerun their workflows, compiler, native binary, or Torch reference.

| Target | Original run | Original job | Attempt | Original failed step |
| --- | ---: | ---: | ---: | ---: |
| native16 | 50107916794 | 154496840254 | 1 | 13 |
| native8 | 50103440246 | 154480867407 | 1 | 12 |

The contract fixes each original commit, workflow, job identity, and every original step outcome. The receiver reads the immutable run-attempt endpoint and original job metadata before and after downloading the full log. It retains the entire original API responses alongside the log and records the full HTTP byte extent and SHA256. Whole identity, gzip, and deflate HTTP bodies are supported with bounded decoding and exact checksum/EOF checks. Authorization is sent only to api.github.com and is removed from signed log redirects; signed URLs and tokens are not saved.

Each original log is limited to64MiB and the two complete logs to128MiB. All bytes are saved before checking the2MiB combined encoded stdout transport bound. If that bound is exceeded, the job preserves the complete original files and emits a full census, then refuses the unfinished stdout transport. It never shortens a log or claims partial bytes are complete.

The byte identity and original zlib/base64 emitter functions are copied byte for byte from the fixed existing recovery helper. Every original byte is emitted with a whole raw identity, compressed identity, exact ordered16KiB base64 chunks, per-chunk text SHA256, and verified zlib roundtrip/EOF. The complete manifest binds each log to its original run, attempt, head, workflow and job.

The new GitHub workflow checks complete current sources, unchanged copied definitions, HTTP content-decoding boundaries, HTTPS redirect restrictions, and original metadata rejection cases before making the read-only original-log requests. It uploads the entire evidence directory and requires a finalized artifact identity. These are transport checks only. The original native8 and native16 failures remain unchanged until their actual causes are fixed and validated separately.

The 2 MiB encoded stdout limit includes every manifest chunk and every original log chunk. Before metadata and each complete original log are saved immediately; later metadata failures retain those complete bytes without a successful reception claim.
