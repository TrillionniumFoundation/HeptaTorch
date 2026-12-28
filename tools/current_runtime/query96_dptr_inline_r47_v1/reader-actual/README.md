# Portable reader preparation history

V1 reached its 20-second alarm while materializing the portable working copy with per-file fsync. Its terminal records exit -14 and zero stdout. The readonly follow-up found exactly seven complete expected files, no other package files and no reader result. No component HIA/native test was executed by V1.

V2 verified those seven files, created only the remaining files, and used ordinary flushed working-copy writes; it retained the same10 CPU seconds,1GiB and20-second alarm. All25 package files were read back and the unchanged portable reader passed in0.04415711300680414 seconds. The product, original338/202 model proof, reader, manifest and transport were unchanged. This directory retains both complete wrapper commands, both terminal observations, the readonly partial-file diagnosis and the V2 actual result.
