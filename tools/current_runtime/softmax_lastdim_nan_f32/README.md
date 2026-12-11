# Pinned AVX2 Float32 Softmax NaN behavior

This source successor repairs NaN sign, payload, signaling-bit quieting, and hardware operand selection in last-axis Float32 Softmax. The full parent is 4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf (1235 functions). The full candidate is f4334d2e6b31432bfbfbc0dc0c72f7afd6a88798da5e5e8ecf3f633ed8c95e59 (1241 functions).

## Source changes

Four existing bodies change: softmax_group, softmax_forward_group, native_softmax_sum_lane, and native_softmax_sum_avx2. Six private helpers are added. All other 1231 parent bodies, all backward functions, and global addf/subf/mulf/divf/expf/logf remain byte identical. project.py constructs the entire candidate and recovers the entire parent, including original separators.

The private binary helper preserves the first hardware-source NaN and quiets signaling NaNs; invalid arithmetic produces the pinned negative canonical NaN. The reducer uses accumulator/value order for scalar and full eight-lane blocks, value/accumulator for a partial tail, and the captured operand order at each horizontal reduction stage. A length-one raw reducer returns its word unchanged, including signaling NaNs.

Both production callers scope maximum and exponential handling to op20 on the last axis. The pinned vector maximum's unordered mask produces all-one NaN words. The exponential wrapper preserves quieted NaN words. Normalization follows reciprocal/value order for full eight-lane blocks and value/reciprocal order for a partial tail. The op21 logarithm branch is unchanged.

## Actual execution

The official reference is CPU Torch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e with AVX2 selected. The 12567 installed reference members were checked before and after actual forward reference capture.

| Qualification | Parent | Candidate |
| --- | ---: | ---: |
| Actual forward frames versus actual torch.softmax | 135 / 345 | 345 / 345 |
| Frozen finite forward regression frames | 45 / 45 | 45 / 45 |
| Actual HIA reducer versus pinned AVX2 instruction reference | 388 / 757 | 757 / 757 |
| Actual native reducer versus the same reference | Not rerun in this stage | 757 / 757 |

The 345 forward frames are 115 input patterns through three real caller routes: softmax_group, softmax_forward_group without gradient (with saved parent absent), and its gradient-enabled delegation route. Real descriptor, storage-token, virtual-address, tget and soft_index logic executes. The middle row of a [3,N] tensor is processed and both outer rows must remain unchanged. Patterns include 15 frozen finite regressions, signed zeros, infinities, quiet/signaling NaNs and distinct payloads in multiple lanes.

The raw reducer covers the original 547 patterns plus 210 distinct/mixed-NaN patterns, including empty input, lengths below eight, complete vector blocks, partial tails and larger boundaries through 129. All comparisons are exact on all 32 bits. No NaN-classification relaxation is used.

The actual forward ELF is 9c27b5024fc30bca6516651cb0d778a4831b464b113b992d4991b71d1349e995 (102400 bytes, 42 exact production dependencies). The actual reducer ELF is 104dd8d821fbd3d62e2558f31cf31333573238fd3c60355c6b9d1d524c449c26 (40960 bytes, 15 exact production dependencies). Both were produced and executed using the pinned HIA compiler/linker; the transport does not replace production numeric or storage functions.

The independent reducer reference follows the actual Softmax AVX2 instruction sites and operand order. Elementwise torch.add follows a different FMA route and is not used as this reference. The original finite layer's 164 auxiliary-reference NaN mismatches and all old failure material remain preserved.

## Evidence and recovery

source-contract.json describes the source-only projection stage; native_executed=false there is historical source-stage scope. evidence/qualification-summary.json records the subsequent actual native qualifications.

recovery/complete-evidence.tar.xz contains full parent and candidate aggregates, both source projection layers, the prior finite evidence distribution, all actual reference/request/response streams, old and new native source/object/image files, strict reducer model/native records, independent instruction-reference material, and pinned compiler/linker binaries. recovery/manifest.json binds every regular member's bytes, size and mode. recovery/restore.py verifies all members and refuses optimized Python. recovery/replay_archive.py validates both complete source inverses and re-executes the restored parent/candidate forward images and candidate reducer against the preserved complete raw streams. See recovery/README.md for commands.

This is a bounded native kernel qualification. The public Tensor/owner protocol, autograd, other dtypes/devices/axes, the entire 1241-function runtime image, and the full ancestry inverse to source800 were not admitted here. Complete PyTorch replacement is not claimed.
