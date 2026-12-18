# F64 single-gradient multiplication: complete local paired cold build

The four-body HIA candidate passed the unchanged original two-build controller. The actual complete source is 11,161,855 bytes, SHA256 3f534214e1577ff18213972d8291356b902b37ba293bc2e1bdf12fa4d0546c75. Both generated executables are 12,562,432 bytes, SHA256 58d343ff754922e686f373787328235d9e330bfcbc4e6fb6e3c4630cbda5d2b8.

The original partitioner produced 30 units. Each build has 97 complete products. All 194 product files were read in full, including modes, and the two complete product sets are byte-identical. No old 29-unit or 94-product count was substituted. The frozen compiler, linker and eight builders remain unchanged. The original process receipts and complete stdout/stderr are included.

The supplemental readback reread all 89 metadata files and all 83 bound inputs. Its first attempt incorrectly assumed executable mode 0755; the actual original inventory records 0500. That failure is retained under readback-v1. The one-expression correction binds the exact recorded mode, preserves every original whole-file check, and passed as readback-v2. The successful cold build itself was not repeated by this reader.

This is source and native-build evidence. No tensor workload or Torch process was executed here, no previous numerical qualification was transferred, and the default runtime/global acceptance counters are unchanged. The complete parent source, producer and source inverses were published in 1fdfbeba76fa3bbc2577c5ce5e0c9ef3b1ba3497.
