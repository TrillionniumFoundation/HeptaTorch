# Original F32 tanh: complete actual reference and numeric diagnosis

The unchanged frozen 16 cases were executed with the actual fixed PyTorch AVX2 profile and the original reference custody checks. The complete native observation was retrieved as a gzip stream, with compressed SHA256, CRC32, exact decoded length and complete uncompressed SHA256 checked before comparison.

The unchanged 14-field comparator checked 104 available tensor snapshots and 1456 fields. Forward words and all nonnumeric tensor fields match. It found 72 differences, all in the logical/storage bytes of first, second and held input gradients. Eight seed-after snapshots are missing because the original native observer failed its unchanged full Owner-byte equality for partial backward. All eight ordinary-backward cases pass the complete observer. No runtime or full lifecycle qualification is granted.

For the n=7 ordinary-backward case at element 6, native and reference both contain output word 0x3f42f7d6 and seed word 0xbf7cd6ea. The actual native gradient is 0xbed45f49 and the actual Torch gradient is 0xbed45f48. Separate square/subtraction rounding versus single rounding of 1-y*y is under investigation. No expected word or tolerance was changed.

The first reference launch had an unknown outcome. Its original identity was formally fenced before the separately journaled v2 scope. Historical execution remains unknown; it was not relabeled as failure or nonexecution.
