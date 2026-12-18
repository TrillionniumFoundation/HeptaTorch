# Complete CE numerical acceptance and training integration

The 3432-function CE image passes the complete fixed-reference join: 203 ordinary cases, 12 rejection cases, 2,667 snapshots, 387 backward cycles and all 37,338 original fields. Root independently reads and decompresses the full 3,848,977-byte report, including 5,966 physical input identities and modes; the complete 12,382 protocol frames and 24,764 Owner endpoints remain in scope. The exact source/native/pair identities are retained. This acceptance does not transfer to the 3471 or 3532 images.

The existing E2E prerequisite checker was exercised against this real complete report. It admits the exact 3432 identities and rejects a mismatched 3471 source. No native process or Torch reference was executed for that review. The separate 3471 E2E staging job has passed the existing 33-file source gate and all 19 original negative controls. Its native run still requires the actual complete CE acceptance on the same 3471 image.

The complete fixed-reference archive is published in reports/ce_owned_optimizer_e2e_v1/complete-fixed-reference-v1. Its four encoded parts restore all 52 files and 49 unique blobs, with whole archive hashes, gzip CRC/EOF, full original modes, the 12-case / 96-cycle / 1,044-snapshot reference, and identical 12,636,109-byte before/after custody. The included portable restore was actually executed successfully.

The existing 3471 triple-operation run has now passed the unchanged original numerical/lifecycle comparator: 16 cases, 324 tensor snapshots and 4,536 fields, zero differences. Its full report explicitly retains full_cold_and_custody_join_completed=false and numerically_qualified=false. The first comparison launch remains historically unknown; its exact original identity was future-fenced before the independent second comparison succeeded. Neither native nor reference was rerun.

This commit also includes the complete 82-file 3471 CE native preparation and 32-file I64 consumer-tool adaptation already reviewed, without transferring any prior numerical qualification. Source and scoped CPU test results do not establish full PyTorch parity. The full rewrite remains open.
