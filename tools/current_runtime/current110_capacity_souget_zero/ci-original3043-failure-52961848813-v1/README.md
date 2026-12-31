# Complete capacity-zero failed-run custody

This package retains the original failure from run 52961848813 / job 163976341555 / head 0904b8470d694f859a06d39205292f6504b37c22. Both 3,043-case workers reached the original 1,200-second deadline after three batches (384 matched, zero mismatched per client). That numerical outcome remains failure.

Root completely read all 341 Git objects: 335 custody parts, three manifest parts and three metadata files. The 160,730,115-byte gzip contains a 740,075,520-byte tar. Its 6,332,589-byte manifest maps 18,394 logical files, including 18,388 original payloads. The full original 18,808-member ZIP census is retained; the ZIP itself and its other non-retained payloads are outside this embedded set.

The separate reader checks every part, CRC/EOF, tar byte, retained content, all 15 wire sessions / 1,515,145 events and all native/replay prefixes. It reconstructs all 8,974 original indexed Owner records and all 1,156 unindexed census/content relations. The interrupted canonical session retains all 925 compressed Owners. Missing final indexes, pointers, replay counts and cleanup results remain missing.

The previous full Owner semantic audit covered 8,107 physical compressed members and 4,101 unique contents. Its complete report, original decoder, pure derivation and 14,812,386-byte linkage are bound. The new reader rechecks these bytes and relations without repeating the prior decompression-based semantic audit or executing a native product.

The reader preserves 90 CPU seconds, 120 wall seconds and 1 GiB address space. All 31 source edits reverse exactly. Five actual gzip controls reject truncation, trailing data, concatenation, a wrong decoded hash and decoded overflow. Local restoration stopped after 108 completely checked files when the executor disconnected; the actual boundary is retained. Independent CI now runs the full reader against the fixed Git originals. A full reader PASS remains pending until its complete original reports are read.

Use CHECK_COMPLETE_ZERO_FAILURE_CUSTODY.py --custody this-directory --report a-fresh-report.json. RUN_COMPLETE_CUSTODY_CHECK.py also captures complete streams, child CPU/RSS, all fixed inputs and both physical-version inventories. Its 130-second outer capture preserves the reader's separate 120-second alarm. CI uploads the complete result after success or failure. Numerical, registry and full-subsystem qualification are unchanged.
