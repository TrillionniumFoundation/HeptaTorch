# Native F32 nan_to_num, revision 4

**Status: source sealed and source-model checks passed; native execution is still required.** The default runtime is unchanged. This extension adds 17 HIA functions to the exact 1063 parent and changes six integration bodies; the resulting standalone source contains 1080 functions. This count is not PyTorch API coverage.

## Sealed identities

| Input | SHA256 |
| --- | --- |
| Complete HIA source | `7679d46f8e0cd6816ac9d13db76b6fa7e7f7a8f5e3f5ffe47e5fc9e1da02a7dc` |
| project.py | `bef5cd73d37a8c78060371186dcb70fbcc458a21ca13c8ad62599ab0dd9f07a2` |
| source-contract.json | `83c1ebd8e8d01f1b308472a1716c45c059b0b637f50839f88aaec320d058c796` |
| Exact 1063 parent source | `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14` |
| Recovered original800 source | `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c` |

## Operator and numerical behavior

The bounded native protocol uses command 3, selector 65557, and autograd graph operation 78. The input handle is at byte 16. Optional NaN, positive-infinity and negative-infinity replacements occupy raw binary64 fields at bytes 24, 32 and 40. Bits 0–2 of the presence mask at byte 48 select the supplied fields. The reserved word at byte 56 must be zero. A mask outside 0–7 or a nonzero reserved word is rejected with protocol error 7.

The defaults are F32 positive zero, maximum finite positive F32, and minimum finite negative F32. Supplied replacements use the existing native wrapped binary64-to-binary32 conversion, including its rounding, infinities and NaN behavior. Forward evaluation classifies each raw F32 word; finite values, signed zeros and their bytes are preserved. The output is separately allocated with the existing empty-like layout rules. Differentiable input views are refreshed before allocation and the original input is saved for version-checked backward propagation.

Backward computes incoming-gradient times isfinite(saved-input) through the existing HIA multiplication bodies. It does not replace this arithmetic with a branch that returns a positive zero: negative zero and infinity-times-zero behavior remain observable. The incoming-gradient layout follows the fixed reference's actual intermediate isfinite operations.

## Actual checks completed

| Check | Recorded result |
| --- | --- |
| Full source sealing | All 716 physically bound input files and the complete byte inverse to original800 passed; aggregate and source proof are retained |
| Source admission controls | 62 changed-source variants refused at both production admissions, 124 total refusals; final static interface scan covers 204 calls |
| Sealer contract controls | Create once, accept identical existing bytes without rewriting, and refuse all six changed/missing/extra/type/order/source controls while preserving the existing bytes |
| Frozen original parser and partitioner | Complete 1080-function aggregate accepted; 22 source units produced; compiler and linker were not run by this check |
| Original numerical and layout source model | 384 arithmetic cases, 20,160 raw F32 word comparisons; 585 layout cases, 1,755 layout comparisons |
| Extended layout source model | All 6,920 additional layout cases and 20,760 layout comparisons passed |
| Prior-failure diagnostic subset | All 345 formerly failing input cases passed; these are a subset of the 6,920 inputs and add no coverage denominator |

The interpreter executes the actual sealed HIA word and layout bodies, recursively including the unchanged mulf, packf and shrjam implementations. Only dptr/getw/putw memory primitives are provided by the harness. The source-model checks do not execute the native allocator, compiled forward kernel, transaction rollback or machine-code backward path. Those are separate required qualifications on the final combined candidate.

## Layout defects found and preserved

The initial 1078-function source passed the original matrix but failed the expanded layout matrix: 1,990 mismatching comparisons, comprising 1,567 intermediate isfinite layouts and 423 gradient layouts. A first normalization correction reduced the remaining discrepancies to 417 comparisons over 345 inputs. The final HIA revision passes both unchanged matrices.

The pinned reference implements floating isfinite as equality multiplied by scalar inequality after abs. Scalar broadcasting prevents the same-shape non-overlapping-dense fast path, and later intermediate outputs can acquire contiguous or channels-last layouts. The HIA helpers now reproduce these stages, including singleton and zero-stride axes. The archive includes the complete fixed reference reports, both failed model reports, the 45 actual intermediate-stage observations, and the exact source derivations. Relevant TensorCompare.cpp bytes match at the pinned oracle and target commits; this does not establish equivalence of the two complete PyTorch revisions.

Revision 3 used the final numerical HIA but failed in the source-sealing wrapper because a create-only contract file already existed. Revision 4 accepts the existing contract only when every canonical byte equals an independently recomputed record. The complete old project/sealer inverses and the original failure remain recorded. No numerical HIA bytes changed in this wrapper correction.

## Evidence and reproduction boundary

See [source and model evidence](evidence/source-model-v1/README.md) for the full archive manifest, authoritative job results, exact available driver commands, reports and prior failures. Reference observations are fixed to torch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, CPU AVX2 and single-thread execution. The target inventory remains commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The preliminary observations here are source-model evidence; the later full native qualification must independently perform its complete reference provenance checks.

The sealer uses unoptimized isolated CPython 3.12 and the sealed 1063 aggregate as its parent. It reads the original helper from ../nan_to_num_f32/layout-helpers.hepta to prove the complete earlier-source inverse, so that dependency must remain available. Historical revisions are retained with their failure status. Replaying archived execution paths requires reproducing their recorded input layout, or making and validating an explicit new binding; silently rewriting hashes or paths is not a valid reproduction.

Neither the standalone 1080 source nor historical qualified images grant runtime qualification to the planned PReLU/nan_to_num combination. Full PyTorch completion remains false.
