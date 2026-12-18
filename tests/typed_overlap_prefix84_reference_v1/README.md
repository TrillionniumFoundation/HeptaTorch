# Fixed-Torch offset-zero prefix84 reference

This source derives one independent reference population from the complete executed 216-case producer (15,543 bytes, SHA256 4aab94e5ff635d6ce7ccc4967fb5889b0fc7c6701ffd490c7fe2d082aa76874f). It does not replace that population or transfer native qualification.

The population contains seven genuinely overlapping leaf layouts, two dtypes (Half and BF16), three original seed patterns and two direct views: 84 cases with 252 backwards. The original six leaf layouts and all requested 72 cases are preserved. Both views start at absolute storage offset zero. The first has shape [extent+1], stride [1] and includes the last visible leaf address. The second has shape [2,extent,1], strides [0,1,1] and deliberately misses the last leaf address. Leaf offset stays one, and physical capacity stays extent+4; no padding workaround is added.

The extra leaf is rank6_visible_vector_boundary: shape [2,2,2,2,2,2], strides [1,1,2,4,8,16], extent 33, physical capacity 37. It contains every relative key from0 through32, including key31 at absolute address32. Common origin zero makes the relative BF16 vector limit31. Omitting the origin shift would use limit32. The unchanged first mixed-special seed assigns positive qNaN 0x7fc1 to logical position32 in the full-span view. This is a source-level expected discriminator; no actual Torch or native result is claimed here.

The full official wheel and all seven selected core files are read and hashed before and after the reference. Exact fixed Torch/version/AVX2/single-thread checks, three backwards, two retained clones, clear after the second backward, all logical and physical words, Versions, complete held matrices and input immutability assertions remain the complete original code. Both original data-pointer and actual StorageImpl identity matrices are retained.

## Source verification

Run the source deriver under isolated Python with no site imports:

    python3 -I -S -B derive.py --basis basis/viewbounds216.py --output FRESH_DIRECTORY

The recorded local source check verified the complete 11-edit forward and inverse transformation, all unchanged observer/helper bodies and the entire original backward/held/clear block. The pure population function was evaluated without importing Torch. The emitted producer is 15,460 bytes with SHA256 873f6e2e967dfe225e898365750f7448ce663614ab7a0b5e292f014f722a46da.

The initial deriver attempt had one unmatched closing bracket in a source-only coverage assertion and failed before producing any output. Its complete source and actual failure observation are preserved. The second attempt changes only that bracket and completed successfully. Neither attempt ran Torch, HIA or a native image.

## Planned actual reference

The producer retains the fixed desktop prefix and official wheel paths from its parent and writes only a new /tmp/heptatorch-typed-overlap-prefix84-reference-c10d-v1 output. The unique reference run has not yet been launched by this source-only commit. It must use the existing original600-second budget, CPU1, memory2GiB, -I -B, AVX2, OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1. Actual request, terminal, failure or success and all raw observations must be preserved separately.
