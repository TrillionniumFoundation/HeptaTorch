# Complete joint3471 CE and owned optimizer training observations

This archive preserves the complete existing 12-case end-to-end training run on the exact qualified joint3471 image. The original native job and original comparison job both ended with authoritative exit 0 and complete stdout/stderr. It contains 662 files and 605 unique full-content blobs, including all 4,770 response frames, the complete 4,425,557-byte native report, source inputs, process records, and the complete 172,431-byte original comparison.

The original 96 cycles yielded 1,044 snapshots, 14,616 metadata-field comparisons, and 9,888 value words: 8,486 exactly equal and 1,402 within the existing finite tolerance. There are zero differences. The original absolute tolerance is 1e-6 and relative tolerance is 1e-5, with exact signed zero and no NaN equality. This is the existing numerical acceptance rule, not a new bit-exact claim.

## Restore and verify all published inputs

Run from the repository root, with fresh destination directories. These commands use Python's standard library and do not execute Torch or the native image.

```sh
python3 -I -S -B reports/joint_training3471_v1/complete-optimizer132-v1/restore.py --parts reports/joint_training3471_v1/complete-optimizer132-v1 --output /tmp/heptatorch-joint3471-image-review
python3 -I -S -B reports/ce_owned_optimizer_e2e_v1/complete-fixed-reference-v1/restore.py --output /tmp/heptatorch-ce-fixed-reference-review
python3 -I -S -B reports/ce_owned_optimizer_e2e_v1/complete-joint3471-observations-v1/restore.py --parts reports/ce_owned_optimizer_e2e_v1/complete-joint3471-observations-v1 --dependency /tmp/heptatorch-joint3471-image-review --dependency /tmp/heptatorch-ce-fixed-reference-review --dependency tests/class_index_cross_entropy_joint3471_v1/evidence/actual-complete-pure-v2 --output /tmp/heptatorch-ce-training-review
```

The 21 external inputs are fully checked but are published separately: the complete original image/source/paired-build report, the original fixed reference and its consumed source/environment/streams, and the qualified full CE report plus its two original fourteen-field comparisons. The restorer joins them by full byte identity. It also verifies the entire XZ stream, CRC64 and EOF, all individual bytes and modes, every original compared input, and the original native/comparison child terminal and complete streams.

The actual root review passed both directly from the whole XZ and independently from the three committed base64 parts, each in a fresh output directory. Python parses the original 64-bit numeric metadata without floating-point conversion. This check restores the observations and retains the complete original comparison; it does not rerun the numerical implementation.

## Retained execution history

Native job: `1a289784fb8-774e-5897`. Comparison job: `1a2897ba207-774e-58b5`. Both actual runs are recorded in `tests/ce_owned_optimizer_e2e_v1/evidence/actual-joint3471-v1`.

The first data-only export `1a2897fd572-774e-58de` remained historically UNKNOWN. Its original request and official future-execution fence are retained; current process quiescence was not asserted. Independent export `1a289824316-774e-58f8` used a fresh output and key, ended with authoritative exit 0 and 1,220/0 complete stdout/stderr, and produced this archive. Only the output directory changed in the exporter, as the full inverse verifies. Neither export runs a numerical workload.

This closes the portable evidence join for these twelve training cases. It does not close the whole PyTorch acceptance ledger.
