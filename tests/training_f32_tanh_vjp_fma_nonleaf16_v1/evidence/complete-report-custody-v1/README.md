# Complete original16 native and strict report custody

The archive contains seven original complete report files (5,301,178 bytes) plus their original path, mode and physical identity manifest. It includes the full 4,470,034-byte native report, both identical 144,707-byte cold admission records, the complete 503,051-byte strict comparison report and exact summaries. No JSON report was parsed and rewritten for archive storage.

The unique read-only custody job 455e completed with authoritative exit code 0, complete stdout and empty stderr. It reread every archive member against the original bytes and mode, checked gzip CRC/EOF and rechecked every original physical file after packaging. The transferred 231,907-byte compressed archive was then independently decompressed in JS: gzip CRC/ISIZE/exact EOF, every tar header, the exact eight-member population, all modes and all member SHA256 values passed. Its strict report was also byte-compared with the separately retrieved eight-chunk original. The independent decoder rejected CRC, ISIZE and gzip-header corruptions.

This is complete report custody. The larger native raw CAS tree remains on H and is not claimed to be archived by this file. Numeric observations and comparison were not rerun for packaging. The original sixteen-case PASS applies only to the recorded FMA source and ELF.
