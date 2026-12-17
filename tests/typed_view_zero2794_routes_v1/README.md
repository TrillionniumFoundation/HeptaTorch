# Actual pinned Torch zero-axis route probes

All 672 complete finite probe cases passed. Each case executes both sum(dim=1) on the actual contiguous typed seed and as_strided(offset=1, zero-axis) followed by clone and backward. The complete backward gradient bytes equal one leading zero word followed by the actual sum bytes. Every input word is retained in a lossless gzip member and is checked unchanged after both actual operations.

The fixed population is Half/BFloat16, outer prefixes 1 and 3, tails 1/2/3/4/7/8/15/16/17/31/32/33/63/64, extents 17/33/65/257, and three finite cancellation patterns. The actual pinned Torch commit is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with AVX2 and one inter-op/intra-op thread. The whole process was restricted to one CPU. The original three complete loaded-member identities were checked before and after; this is not a new verification of the entire installed Torch distribution.

The independent standard-library model follows the complete pinned upstream aten/src/ATen/native/cpu/SumKernel.cpp (Git blob 14641f37fef0d5a0ff3e787510f249519a9447b6), included verbatim. Each modeled F32 addition rounds to binary32 and only the final result rounds to Half/BFloat16. The model retains four accumulators, four cascade levels with the original level/carry rule, and AVX2 load16/pair8 inner reduction with the scalar remainder accumulated before the eight vector lanes.

For this contiguous single-axis population, the route formula matched every output bit:

- tail=1: vectorized inner sum with sixteen typed values per load and eight F32 lanes.
- tail>=16: complete 32-column groups use direct cascade; all remaining columns use the four-lane row sum.
- 1<tail<16: complete four-column groups use direct cascade; remaining columns use the four-lane row sum.

The two outer prefixes independently exercise repeated outer blocks. The report stores all four alternative modeled results, the chosen route for every output, every actual sum and backward result, and all full input identities. There are zero route-model mismatches and zero backward-versus-sum mismatches. These are observed full output-bit comparisons against an explicit source-derived model; internal TensorIterator branches were not instrumented.

probe.py is the exact executed producer. Run it under the fixed Torch interpreter with ATEN_CPU_CAPABILITY=avx2, OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1, using -I -B and a new --output directory. The complete reference helper, process request, stdout/stderr and terminal are retained. This probe does not execute any HIA ELF and does not qualify an HIA implementation. summary.json retains the complete report identity and actual metadata; actual/report.json retains all 672 results.
