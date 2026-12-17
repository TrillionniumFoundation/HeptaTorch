# Independent review of the actual three-axis HIA source

No blocking defect was found in the stated three-active-axis source domain. The reviewed successor is 9,461,791 bytes, SHA256 `757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5`. Independent forward construction and reverse construction reproduce the entire frozen 9,417,336-byte 2885 parent. Exactly three existing bodies change, three complete original-body aliases and six helpers are added, and all other 2,882 parent bodies and all top-level bytes remain identical. Calling only the emitter's body-producing functions in memory reproduced all 44,437 frozen kernel bytes; production main(), a compiler, native tensors and Torch were not executed.

## Geometry and bounded integer solution

The geometry loop accepts positive logical sizes, at most three nonsingleton axes, a positive actual Storage extent and a complete positive-stride span. It maintains product <=262144 by division before multiplication, and span <available by remaining-room division before the next extent product. Singleton axes do not participate in the stride collision theorem. The fallback wrapper first uses the full old geometry path, so the original empty, singleton, two-axis and sorted-stride domains are retained.

The two minimum-selection swaps carry each axis's extent and source stride together. The plan also carries its output weight in the same swaps. After selecting the smallest third extent, k<=64 follows from m*n*k<=262144. Pair orientation uses the exact gcd criterion m<=b/g or n<=a/g and also swaps the two output weights. Thus the selected pair has m<=B=b/g and B>=2 before the inverse is used. The unchanged inverse helper independently rejects mod<=1 before checked division.

For each d=1..k-1, the actual HIA forms T=c*d+a*(m-1)+b*(n-1). It tests T%g before T/g. The lower-bound branch performs T-2*(n-1)*b only when positive, and otherwise sets L=0. It bounds U by both 2*(m-1) and T/a, rejects an empty interval, then computes L+((residue+B-(L%B))%B). The residue subtraction cannot underflow. A value <=U is exactly a collision, so the helper rejects it. The prior independent design census is supporting integer evidence and does not supply native qualification.

The precheck extent product is at most 2^54 and the three-term span sum is strictly below 2^49, so the wrapping operations cannot corrupt the admission tests. In the admitted domain T<2^29; the modular products are below 2^58, and the positive ceiling numerator is below 2^30. Every checked division and remainder has a positive denominator established by its path or by the unchanged inverse helper's own guard.

## Complete plan and address decode

The private plan contains exactly sixteen initialized words in a 128-byte allocation: tag, a, m, u, b, n, v, c, k, w, g, B, inverse, available, count and reserved0. The last store is at offset120 and ends at128. Decoder reads use the same order. It checks marker66, reserved0, count, extent bounds, the smallest-axis relation, complete product and span, a and b divisibility by g, B=b/g and the modular inverse identity before any plane search.

For each z, offset>=c*z precedes subtraction. The pair inverse finds the unique x in the oriented residue interval, checks x<m and a*x<=the remaining offset, and requires exact divisibility by b and y<n. It uses the carried target weights and checks the final destination against the complete element count. The helper returns destination+1; zero remains the hole/refusal value. The plane search has at most64 attempts per element. The bound of16,777,216 attempts for a capacity-sized phase is an arithmetic upper bound, not a native performance result.

## Temporary ownership and retained old behavior

The sole new plan caller remains the complete original leaflayout2849_tensor. It creates the output through the original allocator, reads the current Hold immediately after plan creation, runs the original reduction/scatter path and releases that Hold through the unchanged storage-token-based hold_release. That release does not assume a fixed plan byte count. The new plan has one alloc call and sixteen putw calls; its allocation does modify temporary Owner records. The new decoder itself only reads the private plan and calls the pure pair calculation. No new intermediate graph collection is introduced.

Allocation or later failure continues to rely on the original host shadow transaction for rollback. This source review does not establish that host transaction from unrelated source, and does not substitute for actual full Owner rollback, lifetime and cleanup checks. All original arithmetic, Version, dense-gradient allocation, accumulated-gradient, retained-value and public release bodies checked by the source auditor are byte-identical. Markers through64 and marker65 dispatch to their complete old decoder body; marker66 alone selects the new decoder.

## Execution and evidence boundary

The checker actually exited zero, with its tool response reporting complete source inverse and emitter correspondence. The execution-observation.json file retains the observed command, session identity and exact terminal tool response. The local full report had been produced, but the executor went offline before that report and checker source could be copied into Git or Library. The report is therefore unavailable to this checkpoint and is not replaced with a reconstructed successful report. The later attempt to write this review locally failed; this text was subsequently saved directly as a new Git document.

These checks grant source inverse and emitter correspondence only. All numerical and Owner qualification requires the actual new ELF and its original reference/native/replay gates. Overlapping leaves and unsupported higher-active-axis layouts remain outside this extension. Completion of the PyTorch rewrite is not claimed.
