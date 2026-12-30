# Unified Client inputs: complete materialization passed

Job `1a2c7ab3318-49c7-24558` actually passed on ai395: exit 0, complete durable stdout/stderr, no timeout, and the original 15-second CPU / 30-second alarm / 35-second outer / 256 MiB envelope.

The root read the complete 2,270,795-byte report, compared all ten original derivation fields, checked all 17 payload identities and verified all 2,038 complete reads: 1,528 derivation reads, five inventory reads and 505 final rereads. All 505 distinct input versions were stable using lossless POSIX nanosecond integers. The actual derivation and prepared handoff bytes exactly match their frozen outputs.

The first launch failed before Python started because its single 143,545-byte argument exceeded the kernel argument limit. The error and durable job records are preserved. The repaired launch carries a 57,004-byte compressed bootstrap that validates both full hashes before compiling the original controller. The whole launch inverse changes only the argument and fresh idempotency key. Stdin and all resource settings are unchanged. A real local execve passed, its complete code object matched the original, and four corrupted payloads were rejected. The earlier local generator with a conservative 32 KiB guard is preserved alongside the final 64 KiB guard and actual 57,004-byte argument.

The complete 56-file prepared archive, eight transport-repair files, all source inverses, five local filesystem/refusal scenarios, eight complete compressed payload envelopes and the full actual report/pages are included. The earlier local main reported 19.317731 seconds CPU with a configured 15-second limit; that observation is preserved and does not prove local enforcement. The successful remote run retained the original budget.

This prepares exact inputs for the full unified SOURCE process. Client, Owner, Graph, Query and Adjoint semantic execution and native qualification remain separate actual runs; their result flags remain null/false here.
