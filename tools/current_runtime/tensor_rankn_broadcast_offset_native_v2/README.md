# Exact HIA broadcast-offset native qualification

The complete `rankn_checked_broadcast_offset` helper is unchanged from SHA256 `04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa`. The standalone harness compiles that helper and six exact memory primitives from the frozen 1,317-function parent. The actual 24,576-byte native executable has SHA256 `5c8fe69023fb745e6ee63701a4058d654257253146dad6293770e2f8e78e4d19`.

Actual native job `1a2687159c8-10ced-c102` passed all 109,076 original ordered arithmetic cases and 49 protocol controls in 214 batches. The original cases produced 16,839 successful offsets and 92,237 mathematical refusals. Every successful protocol response echoes the complete original request bytes. The controls include short and malformed headers, invalid array ranges, read-only array aliases, and safe early mathematical refusals.

Independent pure replay `1a268863a81-10ced-c2ae` checked all 109,125 retained request/response/result triples, exactly bound each request to its original case position, and reconstructed every complete canonical result line. It read 57,739,448 raw request/response bytes; all 12 retained-record integrity mutations were rejected. The independent arbitrary-precision arithmetic body was unchanged. No native process or Torch ran during pure replay.

The first harness failed actual compilation because two SSA names were declared twice within the same function. That failure, its exact compiler input and output, and three function-isolation compilations are retained. Version 2 only renames the duplicated invocation variables and adds function-wide duplicate-name admission. The 109,076 original cases, helper body, compiler/linker child limits, object/image limits and stack limits remain unchanged.

The old replay.py is preserved as an original controller. Its pass is not claimed. replay_fixed_v3.py binds the original case order and every individual result row; complete derivations reverse to the full original controller bytes.

This packet qualifies the standalone offset primitive and bounded protocol. It does not qualify Tensor handle ownership, aliasing, allocation, Version, autograd, dtype promotion, a broadcast Tensor operator, or a complete PyTorch rewrite. Canonical 800 remains unchanged. The upstream target remains PyTorch 2.15.0 @31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457, with 2,590 schemas, 688 derivatives and 17 system contracts; closure counters remain 0/0/0.

The content-addressed archive contains complete selected original files, all raw native batches and result lines, both source versions, all derivations, all actual authoritative process receipts, failed diagnostics, compiler/linker inputs and tools, and strict pure output records. restore.py checks every byte and original mode. Paths below the session root are retained relative to it; external compiler/linker files use an explicit _external/ relative prefix while preserving original absolute paths in the catalog.
