# HTOPT067: retain the actual binary64 optimizer step

The frozen 3811 runtime rejects an updated Adam step at or beyond 2^32 in two places: the F64 Tensor-to-integer step reader and the u32 power component. PyTorch's fixed single-Tensor implementation instead increments the actual step Tensor, reads its scalar value with item(), and uses that value as the exponent. The new explicit HTOPT067/version1 path keeps the complete 064/065/066 behavior and adds a distinct wide-step path.

The new reader computes the same F32/F64 +1 that the existing public state increment will write. It then carries that result as a binary64 word, using exact widening for F32. It accepts positive finite integral updated values, including representable values above 2^32 and the genuine rounding/stagnation behavior at 2^53. The new power entry consumes this word directly in the unchanged log/exp/FMA sequence. Fractional, negative, zero, and nonfinite updated steps remain outside this declared optimizer domain. The new power component alone retains the conventional exponent +0 identity. No unbounded integer counter is introduced.

compose.py has actually reconstructed the entire 12,532,488-byte candidate source, verified all 3,811 original function bodies in place or complete private dispatcher aliases, and reversed the whole candidate back to the exact parent. Only the root entry/frame dispatchers change; 14 functions are appended. The full source proof, all affected original bodies, all appended bodies, complete function inverses, the actual parent pair report, and all three fixed PyTorch source files are included.

Reproduce the source with an isolated Python and the exact parent source/pair shown in compose.py:

    python3 -I -S -B compose.py --parent /exact/3811/aggregate.hepta --parent-pair /exact/3811/paired.json --fixed-torch /package/fixed-torch --output /new/output

This v2 packet preserves the real v1 parser failure: separators between newly appended functions were not accepted by the original strict source envelope. The one-line composer inverse removes only these separators; all 14 new function bodies are byte-identical to v1. The unchanged original projector and partitioner have now actually passed, with 31 units and the same compiler/object/stack/call limits. This packet grants source construction and partition qualification only. Actual compilation, legacy frame regressions, a new fixed Torch public-step matrix and zero-difference comparison remain separate pending gates. Original 1,200-second phases, 32,768 external-call limit, compiler/object/stack bounds and 16 MiB image bound remain required.

The exact upstream LICENSE from the same fixed PyTorch commit is preserved in full under fixed-torch/LICENSE, with bytes/SHA/blob identity and the original upstream URL in fixed-torch/origin.json.
