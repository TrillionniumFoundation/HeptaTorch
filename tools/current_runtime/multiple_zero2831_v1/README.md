# Multiple zero-stride axes on exact 2831

This successor adds reverse-dimension reduction for two or more expanded zero-stride axes in Half/BF16 direct-view backward. It changes only tvjp216_tensor and retains its complete previous body under multizero2831_previous_tvjp216_tensor. The original single-axis paths, numerical sum kernels, admission bounds, gradient accumulation, and Owner collectors retain their exact bytes.

## Source and execution identity

The exact 2831 parent is b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963. Composition produces 2,841 functions and 9,283,804 bytes, SHA256 eefc98e9d91675263e9a93cf74a26a0fca84145736d99ef71dc9a2230914470d. The first actual cold build produces 54 objects and an executable of 10,702,848 bytes, SHA256 9ae89790f55ef90a53268d90bcaa400c4a7a950f818f977a1c611562298737ca. Its partition prefix is hiamultizero2841. All 55 native processes, all three outer processes, and all 15 whole inputs were captured and checked.

The admission proves the entire 2831 byte inverse, unchanged non-function bytes, every original unchanged function, all function SSA and block arities, new internal call arities, and the complete acyclic call graph. Source admission and cold compilation do not establish numerical qualification.

## Reduction and lifetime

The fixed PyTorch FunctionsManual.cpp implementation at commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e visits output dimensions from last to first. It squeezes singleton dimensions and performs a separate sum for each expanded zero-stride dimension. Each sum retains the original Half/BF16 dtype.

This implementation follows that order and writes each intermediate result through the existing two-byte typed store after the existing sum kernel casts it. The first stage reads the actual physical seed layout. Later stages use newly allocated canonical typed tensors. Retaining reduced dimensions with extent one preserves the same physical element order and reduction coordinates as squeezing those dimensions.

Each intermediate uses the original typed Storage, Version, descriptor, and geometry constructor. It carries the existing unpublished marker 2. Both original callers end with finish_command, which clears that marker and invokes the unchanged complete Owner collector. No new public lookup or intermediate global collection is introduced. Allocation errors remain visible to the original transaction retry or rollback.

Admission retains rank at most 64, positive base/view element counts at most 262,144, exact view/seed shape agreement, independent seed storage/version, full physical bounds, a contiguous base, and an injective remaining nonzero-stride geometry. Each reduced extent is at least two, so at most 18 expanded axes fit the element bound. The sum of all intermediate element counts is strictly smaller than the input count; total intermediate data is below 524,288 bytes, and each geometry block is at most 1,088 bytes.

## Actual minimal regression

The frozen 2831 diagnostic contains 12 legal cases: both dtypes, base storage of one or nine elements, and three seed populations. All creation, view, clone, and retain operations succeeded on 2831, followed by backward status 2 with complete Owner rollback.

The exact original observer and reference were then used on this actual 2841 binary. All 12 backward calls succeeded with every original leaf/retained-clone gradient bit and Version assertion, held-gradient release, view/leaf/seed release, and all eight Owner table assertions. The run captured 468 complete Owner observations, representing 318,754,944 logical bytes; every byte of all 173 unique compressed Owner members was independently read back.

The stage-rounding example distinguishes the required implementation from flattening: Half seeds [[2048, 1, 0], [-2048, 0, 0], [0, 0, 0]] give zero after the two separate typed sums, while one flattened float32 sum followed by a cast gives one.

The complete cold build, all 15 original inputs, original readers, exact reference, source adapters, terminal streams, and minimal12 raw evidence are preserved in HeptaTorch_MultipleZero2841_ColdBuild_AndMinimal12_Originals_v1.zip. Broader populations and inherited regression results have separate receipts and must be assessed under the same executable identity.

