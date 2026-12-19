# Complete original 3840 admission records

This packet preserves all 87 files from the successful readonly admission job `1a28f8ad6da-774e-9595` and the original archive job `1a28f96c504-774e-9602`. The 6,499,520-byte admission is complete. Its archive was transferred as 28 chunks from one immutable version, then checked independently for whole gzip SHA, CRC/EOF, uncompressed SHA, every member byte/SHA/mode, all integer physical identities, the complete parent report, and the source/capacity evidence join.

Run `python3 -I -S -B recover.py --package <this-directory> --output <new-directory>`. The restored `originals/actual/admission.json` is the exact original report; `originals/package/` contains all 78 admitted source files. The raw aggregate, compiled objects, and ELF bytes are not included. This archive is readonly build-admission evidence and grants no new numerical, original14, or original35 qualification.

`recover-basis-v1.py` and `recovery-schema-fix.json` retain the initial local recovery-checker assumption and its complete single-edit correction: physical inputs are complete records containing a seven-integer physical field, rather than bare tuples. No original evidence was modified.

Two original numerical consumers were launched once after binding passed. Their frozen requests and launch SDK records are included under `numeric-pending/`; they were still running at this packet's preparation and have no numerical PASS asserted here.
