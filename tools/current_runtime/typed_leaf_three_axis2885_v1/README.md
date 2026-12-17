# Exact three-active-axis leaf layout successor

Actual2894 extends exact2885 for Half/BF16 non-overlapping leaf layouts with exactly three active positive-stride axes, rank up to 64 and at most 262,144 logical elements. Its three public layout wrappers retain their entire prior bodies as aliases. Six new HIA helpers provide exact injectivity and physical-address-to-logical-gradient decoding. Every other parent function remains byte-identical; the entire 9,417,336-byte parent is recovered by an independent inverse.

The creation predicate selects the smallest active extent k. The existing element bound implies k <= 64. It verifies exact pair injectivity, then checks all possible nonzero third-coordinate differences with a bounded linear Diophantine test. This retains the divisibility test before quotient/residue, branches before unsigned lower-bound subtraction, and verifies full Storage span before using the arithmetic bounds. Geometry admission performs no allocation.

Backward stores one 128-byte private Hold plan with marker66, carrying each physical axis together with its actual output-stride weight. The inverse searches at most64 planes per address. Prior rank markers through64 and the exact two-axis marker65 retain their whole original implementations. Successful Hold release and failure rollback follow the unchanged parent caller and host transaction mechanism. No tensor-sized inverse table or intermediate global graph collection is added. Modulo multiplication and pre-guard coordinate products remain below2^58 under the checked Storage bounds.

## Actual result

The new cold build completed55 object compilations and one link, plus all three outer processes and15 fixed inputs. The original complete artifact reader independently read every object and process and recomposed the whole parent inverse before and after native execution.

Source:9,461,791 bytes, SHA256 `757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5`.
Native:10,883,072 bytes, SHA256 `3e2a8b5ce3b83a9b6c55911c777fd97f144f2b7853cc62e7105b870698c84d72`.

The fixed four-case population uses shape(2,2,2), strides(2,3,4), offset1, both dtypes, and identity/direct-view clone chains. Fresh fixed Torch produced all4 references and12 backward results. Actual2885 failed the first clone with status7 after6 completed frames; the fail-fast gate therefore completed0/4, and only the first failure is claimed as observed. Actual2894 passed all4 cases and12 backward calls:168 frames,636 complete Owner observations,151 unique Owner capsules,104,853,600 unique expanded bytes read and441,783,168 logical Owner bytes. All original numerical, Version, physical Storage, retained-gradient, clear, release and Owner assertions remain unchanged.

An initial source draft exceeded the fixed16 block-argument limit. The original checker rejected it before native compilation. Its full generator, HIA and failure are retained. The corrected geometry loop carries the validated node and reloads rank/shape/stride addresses, preserving the predicate while meeting the unchanged limit.

## Complete originals and scope

`HeptaTorch_ThreeAxisLeaf2894_CompleteColdAndNative4_Originals_v1.zip` preserves all557 files and128,262,628 original bytes, including the complete cold tree, actual toolchain copies, exact parent/source inputs, failed source draft, and complete new4 raw outputs. ZIP22,000,530 bytes, SHA256 `cd60a981598c0e57c1fd21eb1f71b16e8efc23412938ce253529d18439d0cd5f`, Library `libfile_fde3_f-fa2f601b63e081918acea08821817798_8da960a3c0b48191a74898256d846263`. All paths, bytes, modes, links, ZIP/GZIP CRC and EOF were fully read after Library creation; returned xattrs were verified.

The original2885 failure and fresh reference are separately preserved in `HeptaTorch_ThreeActive4_FreshReferenceAndActual2885Failure_Originals_v1.zip`, SHA256 `845c0f3fd069a15199c5e2060fb3c3c2ad52123cc16814e895241b640d58d7d5`, Library `libfile_fde3_f-8d24328ecd1c8191b23f7197fe85d2fa_8da960a3c0b48191a74898256d846263`.

The independent integer-model review is source-only; it does not replace native numerical qualification. Original32, original24 and the complete original816 are separate same-image regression tasks. Their prior actual2885 results are not transferred. More than three interleaved active axes, broader new three-axis numerical populations, and a complete PyTorch rewrite remain outside this four-case result.
