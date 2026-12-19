# Complete old public156 reference recovery

Original read-only restoration 1a28fa28664-774e-9671 succeeded with exit 0. It read every byte of all 33,019 indexed archive members (80,169,352 bytes), verified the complete 43,728,864-byte original archive and all six Git blobs, and restored the seven reference files. The original compiler or Torch was not executed. This directory retains all seven original reference files, the authoritative original job records, and every original complete gzip read chunk, including the SSH255 read failure before its read-only recovery.

Run `python3 -I -S -B restore_reference.py --output <new-directory>` to reconstruct the exact original files and indexed modes. Their historical physical inode identities are not inherited. The original reference checks only three loaded module file identities before and after collection; this record does not turn that into full installation custody.
