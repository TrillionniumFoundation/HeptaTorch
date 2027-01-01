# Complete SGD duplicate-parameter custody

Additive to core ledger 220f940f1de9d64483824d827d62558fedb24928.

The exact ZIP contains all 579 files in the finished task directory (29,981,771 original bytes), plus their full inventory: 580 members and 30,370,756 expanded bytes. Its 1,926,710 bytes have SHA256 6455f8270255a2ae36aa9d2c3963851807279c3ab666a382c18e4172a3fcf7c1 and are completely preserved in five base64 JSON parts.

Capture session 56816 actually passed: 3.866935821 CPU / 4.096285460 wall seconds, exit zero. It verified all original file bytes and nine metadata fields before and after, and independently checked every member's CRC, SHA256, Git SHA1 and DEFLATE EOF.

Restoration session 2022 actually passed: 1.242281201 CPU / 1.244881515 wall seconds, exit zero. It reconstructed the complete ZIP from all five parts, independently verified every member, and restored all 579 files. New physical identities are explicitly separate from historical identities. Original bytes, mode and mtime_ns were read back after restoration.

The complete tree retains fixed Torch 26/261 success, old-client duplicate failures, candidate-v1 ESRCH failure with only 140 partial stages, and independent candidate-v2 26/261 success. All original frames, events, transport, process records, controls, source inverses and isolated client files are present. No original failure changed.

Runtime/image/build inputs and the installed Torch site are separately bound external inputs, not embedded in this task carrier. No cgroup, full Owner, full SOURCE or full PyTorch qualification is granted.

Restore with:
    python3 RESTORE_COMPLETE_TASK.v1.py --carrier carrier --index-sha256 9db2d671864719f9d00b5a715f520a555f6424d36b188be0a9a6eac95e644dc7 --output /absolute/new/evidence-root

The restored tree is under restored/original. The reader never executes archived code, native images, VMs or models. Historical requests retain their original paths.

