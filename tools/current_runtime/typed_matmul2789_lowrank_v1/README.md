# Native Half/BFloat16 low-rank matmul

This extension adds same-dtype Half and BFloat16 matmul for ranks 1–4 using native HIA. The existing F64 geometry, shape, broadcast, empty-extent, work-bound and output-version routines are specialized with complete inverses. Each dot product widens its input words to F32, performs sequential native F32 multiplication and accumulation, then rounds once to the output dtype. The entire previous matmul function and all seven F64 helpers remain byte-identical under the retained previous entry.

The argument gate admits opcode 32 only for dtype 5/6; global validators and other opcodes are unchanged. Inputs requiring gradients are explicitly refused. Higher-rank requests delegate to the whole parent. Native compilation and numerical qualification require separate actual reports; this source package alone makes no such claim.
