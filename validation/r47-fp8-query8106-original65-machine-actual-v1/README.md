# Fresh FP8 + query8106 image: complete machine and stack readback

This packet preserves the complete actual readback of the fresh 26509ccc image and its c6d8 source index. All 64 source/object pairs, decoded frame records and call matrices, original 65 compiler/link records, complete link payload and every stack path were checked. The original limits remained fixed. The maximum path is 459,408 bytes; adding the original 4,096-byte reserve requires 463,504 bytes.

The original process completed with exit 0 in 167.68546286798664 seconds under the 600-second / 4-GiB cgroup. It did not execute a compiler, HIA model or native tensor behavior. Full 3,043-case behavioral qualification is pending for this image.

The original 386,312-byte compressed proof is preserved as base64, with the compressed and decoded identities in PROOF_TRANSPORT.json. The decoded proof is 3,843,767 bytes. No original JSON record has been reserialized. The raw observer, supervisor, process streams, terminal records, preparation program and preparation input are included. CONTROLS14_LEDGER.json names all 14 original immutable controls. Original ELF files remain at the exact physical locations and hashes recorded in the proof and report; this archive does not embed those binary products.
