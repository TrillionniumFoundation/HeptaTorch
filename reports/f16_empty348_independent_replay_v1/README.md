# Independent replay of the saved Half empty-view executions

The separate debug24 and complete 348-case executions both pass this independent saved-artifact reader. The reader ran once under `-I -S -B`, exited 0 in 27.469 seconds, and produced 623 bytes on stdout and an empty stderr with both streams closed.

For the full population it replays all 6,612 original request/response frames and 17,748 ordered Owner observations. It independently reconstructs each of the 19 commands per case, including full geometry and seed payloads, and compares every wire byte. It decodes all original Owner payloads, reconstructs all 84 descriptor words and complete public/Storage/Version rows, and compares the complete first-gradient, second-gradient, and held-alias objects with the saved results. The complete actual reference row is retained and compared, without dropping fields.

All 68,448 logical gradient words and 68,448 physical gradient words in the full348 population agree with the saved actual fixed-PyTorch reference. Initial versions are preserved: 156 cases have 0→1 and 192 have 1→2. The old held gradient shares the actual Storage and Version handles of the current gradient. Every leaf byte, including holes, and every input-seed value and Version is checked. Final cleanup walks every row in all eight object tables and every descriptor-page record; only the precisely owned descriptor-page storage and holds remain.

Including debug24, the replay consumes 7,068 wire frames, 18,972 Owner observations, and all 5,346 unique Owner files, decoding 3,735,584,256 bytes. It checks 7,232 physical source/artifact files and then fully rereads them, preserving bytes, modes and physical identity throughout.

The exact native image is 11,128,832 bytes with SHA256 `736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b`. The original complete cold binding before and after each native execution is identical, 1,051,636 bytes with SHA256 `c4ba4a1614427d79a666483bb8ef31cf712f869966882639de96d9cc7826b5de`.

## Scope and shared component

This is an independent physical/protocol replay of saved executions. It does not execute native code or import Torch or NumPy, and it is not a second numerical oracle. Numerical expectations come from the unchanged actual Half reference report. The fixed 6,156-byte original `Memory` byte decoder is explicitly shared; command reconstruction, event ordering, complete result joins, tensor/alias checks, source comparisons, and final population checks are implemented in this reader. An audit hook rejects child-process execution and Torch/NumPy imports in the reader.

The original Half archive is published under commit `d71dffdda14ae577bad30a8b1149f97f2e270022`. No original archive file or producer was modified. This review grants no separate original876 or joint35 qualification.

## Complete evidence

`complete-report.json.gz.000`, `.001`, and `.002` concatenate in that order to the complete gzip. `complete-report-manifest.json` records every part identity, the complete gzip identity, and the full uncompressed report identity. No report fields were reduced. The raw report is 26,411,947 bytes with SHA256 `6f9671101145c598670830dde5bd050309200504cad55a9e179f63e2c09f10fc`.

`replay.py` is the exact executed reader. `run_supervised.py` and the five files under `execution-v1/` preserve the original request, actual process start, terminal, and full streams. `summary.json` is an index; the complete report and original evidence remain authoritative.
