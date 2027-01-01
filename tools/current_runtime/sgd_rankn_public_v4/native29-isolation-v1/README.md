# Complete public SGD entry-header diagnosis

The original 4512 native build compiled 25 units and refused unit24 with exit 2, empty stdout and empty stderr. Its unit00 already contained u64 int.div.checked and compiled successfully. No claim that division was globally unsupported is made.

All 29 newly added complete functions were independently compiled against the exact original 173 ABI declarations. All 29 exited 0 and passed the original 4,962-byte ELF inspector. These isolated objects are diagnostic and are not a linked runtime.

The only modified pre-existing unit24 function, sgd_scalar64_command_v1, changed its entry block to rankn_dispatch while its function header retained the old sv3_* formal names. A further three real compiler calls observed: the unmodified 5,052-byte function refused with exit 2; the header-only 5,042-byte candidate passed; the complete 239,777-byte unit with that same 10-byte reduction passed. Every block, instruction, call, parameter type and result type was preserved. The full unit object is 299,944 bytes, SHA256 f0251313dfae2f2f0a7de461b819e64cf18e62d84f445430b41f6d38ad9e41d6.

The complete 204-member archive preserves all 32 actual diagnostic inputs, output streams, ELF objects, independent inspector output, source relations, controllers and reports. Its 1,485,823 bytes were read in 23 fixed-version pages and frozen in three complete page groups. The archive contains 9,715,495 decoded bytes; all member CRC, SHA256, Git identities and EOF were checked. Original stdout for both supervising jobs is retained without truncation.

Original compiler identity: 729,088 bytes, SHA256 b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f. Each child retains the original 120-second timeout; the diagnostic controller retained 600 CPU seconds, 600 wall seconds, 4 GiB and nice 19. Every original source and object cap is unchanged. Archive capture used 10 CPU seconds, 15 wall seconds and 256 MiB.

The first read of archive pages 8–15 encountered a non-JSON remote-helper response before a group was frozen. The read failure is recorded. The subsequent reader preserves every raw response before parsing, and all successful pages remain bound to the same original file version. No compiler process was retried.

The 4512 and 4518 full source/profile propagation is a separate delivery. Whole-runtime native, linker/image, Owner, SOURCE, Core and universal PyTorch qualifications remain ungranted by this diagnostic package.
