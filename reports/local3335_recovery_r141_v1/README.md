# Exact 3335 source reconstruction on an independent local executor

All 761 inputs are the complete frozen portable3335 checkout from cd69d46ea4c40d2fca4536ca571bbfe3129ff577. Recovery copied 651 byte-identical ordinary local files and obtained the remaining 110 complete files from that exact Git commit. Every byte count, SHA256 and mode was then checked before and after the original composer ran.

The original portable3335 composer and all predecessor source gates executed unchanged, with exit 0, complete 20766-byte stdout, empty stderr and no running descendants. The independently reconstructed aggregate is exactly 10930800 bytes / 07a3ea8703cc5a7ae5b4f79a60678495544ff35cd607396d33a8f2fc12f4ebad. Its source gate records 3335 functions and a 29-unit partition.

The local fixed compiler and linker were also read in full and match b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f and 63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68. This recovery establishes a second usable source and toolchain location while remote result reads are delayed. This report is source reconstruction evidence; it does not claim an additional native numerical qualification or promote the default 800-function manifest.
