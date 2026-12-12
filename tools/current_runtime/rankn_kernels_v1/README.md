# Combined rank-N HIA kernels

The explicit `kernels1466` profile combines the complete `index_select1434`
runtime with rank-N `cat`/`stack`, I64 unary operations and I64 broadcast bitwise
operations. Tensor computation, allocation and dispatch execute in native HIA.
Python constructs sources, transports requests and reads evidence.

| Identity | Value |
| --- | --- |
| Parent functions | 1,434 |
| Combined HIA functions | 1,466 |
| Fresh compiled objects | 28 |
| Complete source SHA-256 | `d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180` |
| Native SHA-256 | `aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0` |
| Manifest SHA-256 | `16326f3ed3216eb47d9657dd5a70f46f80940e4ab0d7c8e331a13321b372fd49` |

## Source composition

`components.json` fixes each original composer and complete source identity.
`compose.py` reconstructs every component from its complete parent, verifies
its whole-source inverse and copies every added operation body unchanged.
Only the added previous-dispatcher wrappers are rebound to form one chain.
All 1,433 non-dispatch parent functions remain byte-identical.

| Opcode | Operation | Scope |
| --- | --- | --- |
| 147–154 | Existing rank-N tensor, reductions, arithmetic, comparisons and index selection | Complete parent preserved |
| 156 | `cat`, `stack` | Same dtype among F32, Bool, I64, F64, F16, BF16; output rank at most 64 |
| 157 | `neg`, `abs`, `sign`, `bitwise_not` | I64, rank 0–64 |
| 158 | `bitwise_and`, `bitwise_or`, `bitwise_xor` | Broadcast I64, rank 0–64 |

All new operations are bounded no-gradient CPU interfaces. Mixed dtype
promotion, `out` overloads, accelerator execution and full autograd remain
outside these component protocols. `stack` accepts input rank at most 63.
The protocols retain their allocation and work bounds. Join preserves the
observed contiguous and channels-last output cases and the special skipped
one-dimensional empty-input behavior in Bool normalization.

Opcode 155 is unimplemented in this profile. Its unchanged legacy fallback
returns status 4. Invalid action/version on a registered new opcode has that
protocol's status 7. The shared source check follows all listed dispatchers
through to the original legacy fallback; it does not infer missing opcodes.

## Build

Use the [shared build entry](../rankn_current/README.md) with its pinned native
compiler and linker, selecting `--profile kernels1466` and a fresh output
path. Two independent cold builds produced identical complete source,
manifest, all 28 partition sources, all 28 objects and executable: 59 equal
outputs. Build receipts keep the actual original paths and process records.

## Retained qualification after recovery

The complete source survived in the independent 249-file snapshot. A fresh
cold build reproduced the native image and all 28 objects. Complete unary
(1,295 inputs / 5,180 Torch calls) and bitwise (2,559 pairs / 7,677 Torch calls)
gates were executed again; full independent replay passed 4,006 and 8,109
frames. Resource failures, recovery and whole-Owner rollback are retained.
All seven source profiles also passed their separate source-only gates.

[Records and restore instructions](../../../evidence/rankn-kernels1466-native-20261212/README.md)
distinguish fresh retained execution from old records lost in the reset.
Join and mixed-family replacement runs have distinct controllers and records.
The original35/F64 adapter remains a separate gate. Default integrated1409 and
canonical-runtime qualification are unchanged. Finite CPU/no-gradient cases
do not close the full 2,590 native declarations, 688 derivatives or 17 systems.


The regenerated join matrix, 12 lifetimes/OOMs/recoveries and 56 Bool cases
pass independent replay from the retained split archive. All 72 mixed-family
cases also pass complete replay. Current component gates cover 22,989 frames.
Original35/F64 and full upstream acceptance remain separate and incomplete.
