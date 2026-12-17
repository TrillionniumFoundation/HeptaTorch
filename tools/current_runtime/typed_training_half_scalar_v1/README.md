# Half scalar multiplication AD after the combined 2975 source

This independent source layer adds multiplication of a Half/BFloat16 AD left operand by a same-dtype noAD scalar on the right. Its exact parent is the complete 2,975-function source, 9,697,002 bytes, SHA256 `7b3ba582690c50f446621e1a20852ad20011735a10994d7e26934e06733ad674`.

The candidate contains 2,986 functions, 9,738,753 bytes, SHA256 `239be01e53e46e86c33fe15bfee5587e7bd60d14ae0664b568c2f2e8c36b7dc2`. It adds eleven complete helper/alias bodies and replaces seven complete bodies. Every byte of the parent is recovered by the recorded full inverse.

## Runtime design

The new binary wrapper validates both real operands before reading their fields. Its numeric domain is multiplication, matching dtype 5 or 6, a fully validated AD left chain, and a fully validated noAD right scalar. The complete existing Half multiply kernel remains unchanged. The private numeric path already admitted by the preceding Half layer supplies the forward arithmetic and retains the original scalar rounding, layout, NaN and allocation behavior.

A complete declaration-only copy of the existing typed F64 record wrapper invokes the original generic record chain. It retains both parent nodes and binds the original Saved snapshot for the right scalar. The left operand is not saved for this constant derivative. The entire original Half unary structure is specialized for graph op3: only the second-parent word and Saved288 change from zero predicates to explicit full object validation. Shape, dtype, all descriptor words, Storage, Version, gradient binding and retained-gradient predicates remain present.

Before allocating gradients, the full chain traversal checks the right Saved snapshot and its actual Version. Backward uses the original noAD Half multiplication on the incoming gradient and scalar, followed by the original retained/leaf layout helper. The original backward accumulator remains complete. With retain disabled, the original Saved release helper handles the op3 snapshot. Both complete GC wrappers recognize the new op3; original incoming-edge census and ordered two-parent/Saved release are retained. All F64, Half neg/square, clone, command and public 60028 implementations remain unchanged by this layer.

## Actual source validation

The complete original strict source parser, SSA/block/call ABI validation, function DAG, inherited readonly closure checks, and the new complete readonly closures passed. Current dependencies include 467 whole bodies; the parent dependency inventory includes 2,500. All five actual corruptions were rejected after rebinding their complete source identity: missing original binary fallback, wrong Saved slot, wrong scalar rank, changed original numeric guard, and changed original command admission.

The actual supervised freeze completed in 1.471 seconds; the source gate completed in 11.740 seconds. Both exited zero with empty stderr, both EOFs, no forced cleanup and no remaining descendants. Complete source, process, request and stream evidence is retained in `evidence/actual-primary-source-v2`.

The first supervisor request mistakenly named its own fresh output as the parent. It failed while opening the nonexistent parent, before emission, source freeze or native work. Its complete request, source and streams are preserved separately. A fresh v2 request used the exact complete 2975 source; no production file changed to resolve that request-path error.

## Entry points and limits

`compose.py --parent <complete2975> --repository <repository> --output <fresh-output>` runs the complete source gate. `build.py --repository <repository> --parent <complete2975> --compiler <fixed-compiler> --linker-image16 <fixed-linker> --output <fresh-output>` preserves the complete original image16 cold driver and its object/process/ABI/stack predicates.

This publication contains source admission only. Actual cold identity, original 12/48 comparisons, all controls, complete Owner replay and lifetime tests remain separate requirements. It does not grant new numerical, Oracle or runtime qualification and does not reinterpret the earlier 2975 results.
