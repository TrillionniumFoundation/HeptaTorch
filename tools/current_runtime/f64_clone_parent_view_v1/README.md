# Native F64 views through dense clone parents

The HIA runtime now creates tracked F64 strided views on dense clone parents and
propagates their gradients through the complete clone chain to the original leaf.
The view retains its clone's Storage and Version, while every clone still owns
independent storage. Logical view gradients scatter into the clone's coordinates
before the reverse traversal. Retained clone gradients receive an independent
copy; repeated backward calls accumulate each incoming edge once.

The implementation adds one bounded parent-chain validator and changes six whole
HIA functions. Each parent edge is strictly older than its child. Clone owners
use the existing complete child-view census and retain the original clone and
Saved-state validation. Matrix multiplication follows the view's clone chain to
the real leaf. All numerical tensor work executes in HIA.

## Executed validation

Both baselines were executed on a fresh 31-unit build of the already published
matmul runtime. The new checker expectations were frozen before their first
native observation.

| Matrix | Published matmul baseline | New clone-view image |
| --- | ---: | ---: |
| Clone-parent views, depths 1 and 2 | 2 / 36 | 36 / 36 |
| Clone-parent matmul, depths 1 and 2 | 0 / 36 | 36 / 36 |
| Six unchanged published regression matrices | Previously qualified | 363 / 363, newly executed |

The 435 passing cases include overlapping and zero-stride views, scalar and empty
views, rank-four geometry, the existing 256-element boundary, rejected capacity
and bounds, direct backward, sum and binary composition, signed zero, retained
gradients, repeated backward, stale Saved versions, same-frame rollback and freed
graph retries. Matmul cases also cover independent and shared clone parents,
identical views, vector operands and batch broadcasting. Expected values and
gradients come from scalar coordinate enumeration, independently of native output.

The unchanged 363-case suite contains 16 strided, 8 permutation, 9 binary,
260 frontend/leaf, 52 lifecycle and 18 matmul cases. Every runner and all 19
binding/test inputs match their published full-file identities. The original
expectations and source bodies were preserved.

## Source and build identities

The projected source contains 3,746 functions and is 11,867,580 bytes, SHA256
`4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5`.
The full aggregate contains 3,950 functions and is 13,008,559 bytes, SHA256
`72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8`.

A fresh compilation of all 31 units and one link produced a 13,783,040-byte
executable, SHA256
`6035a774219f89be4a979812e636b1885abb78b3a6a20364cb5006e270cb4a81`.
No object files were reused. All 14 compiler/linker/stack limits are unchanged;
there are 32,353 external calls. The maximum native stack path is 358,816 bytes,
plus the existing 4,096-byte reserve. Source admission verifies whole-function
inverses, unchanged signatures and bodies, all imports and all 31 unit limits.

`prepare.py --basis <published-matmul-prepared-source> --delta delta-v1
--output <fresh-directory>` composes the source using exact parent pins.
`check_native.py` and `check_matmul.py` each accept the original Python binding
repository, a specific native binary and SHA256, the matching runtime source,
and a fresh output directory. The generator scripts and their derivations retain
the exact original and replacement bodies for review.

## Evidence and scope

The complete original payloads are published under `complete-archives-v1`. Its nine archives contain 32,887,024 compressed bytes and restore 4,082 original file occurrences totaling 203,172,940 bytes. Independent restoration checked every original byte and mode, including both failing baseline matrices. Every Git payload file was read back in full. The original source/results manifest records the first publication stage; the complete archive manifest and readback records record the finished payload transfer.

The supported parent chain here consists of dense F64 clone nodes ending at a
leaf and uses the existing bounded view geometry. Arbitrary nonleaf view parents,
all dtypes, all operators, device backends and complete PyTorch parity remain
separate work. The default qualified runtime and broader acceptance contracts
are unchanged.
