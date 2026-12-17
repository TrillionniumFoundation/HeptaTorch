# Native F64 tanh for the fixed reference's Z0 HA numerical profile

This change closes an observed exact-byte difference in the existing F64 unary-input matmul path. The original runtime returned `0x3fdd9353d7568af3` for `tanh(0.5)`; the unchanged actual PyTorch reference returned `0x3fdd9353d7568af4`. The difference reproduced with 1, 4, 8 and 16 elements. It was a mathematical kernel difference, independent of the new command 58 partial-backward semantics.

The fixed reference uses `ATEN_CPU_CAPABILITY=avx2`. That setting chooses ATen dispatch; MKL VML makes an independent selection. The pinned PyTorch source's `aten/src/ATen/cpu/vml.h` calls the MKL high-accuracy F64 tanh path when MKL is enabled. Diagnostic calls into that same installed reference library matched the frozen observations for its Z0 HA kernel; L9, EX and E2 HA returned the original differing last bit. This identifies the numerical profile being matched; the HIA executable does not call any of these reference kernels.

The new HIA function uses the complete public glibc-2.41 AVX512 tanh coefficient table: 16 intervals and 304 binary64 words. It reconstructs the split constant and linear term in the Z0 HA operation order. Every subtraction, multiplication, FMA, addition and sign operation runs through existing HIA implementations. There are no tensor-input lookup corrections and no runtime calls to MKL, PyTorch or a host math library.

## Source, attribution and inverse

The complete upstream file, original copyright header, `COPYING.LIB` and `NOTICE.txt` are included. `NOTICE.txt` maps the public columns to the HIA polynomial and records the exact source and coefficient identities. `compose.py` reads only this public source and the pinned complete HIA parent, never observed tensor outputs or native-library coefficient bytes.

Only `f64ad_precise_tanh_word` changes. The full original function is preserved as `original-kernel.hepta`; replacing the complete new function with it recovers every byte of the parent. There are no added or removed functions. Forward AD/no-AD dispatch, all VJPs, Saved state, command 57 and command 58 are unchanged.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete standalone parent | 9,511,653 | `641993b6bb66c198814ef2cd96a6dccf76be2cf0ebff7339a82c89d6133dc786` |
| Original tanh function | 75,361 | `33a8071dca205d266ac4586b4a94d8c84bc667abbe721aadde09e8986779f72e` |
| New complete source | 9,481,974 | `2b84561bd482c3f4ca410f5eaae195b03bca83f05b4c80d5a73ef666e46c44e8` |
| Cold-built native executable | 10,928,128 | `f0e0a693632f890168295954843da33a272e44251ad63d43376b54ec695f4a1f` |

The standalone census stays at 2,859 functions. The native build uses the fixed compiler/linker, all 55 units, 56 processes and no reused object files. This function count describes that artifact; it is not a PyTorch coverage metric. The donor is intended for a complete inverse-checked graft into the later integrated baseline.

## Actual native qualification

Both populations below use the original `reference.execute` and command 58 `native.execute` functions without changing their comparisons. Fixed PyTorch 2.15.0+cpu, commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, passed all 11 original provenance checks in each reference process. Each native case checks exact logical and storage bytes, tensor layout, Version, gradient object identity, repeated backward/clearing and complete Owner lifetime.

| Population | Result | Frames | Complete Owner endpoints |
| --- | --- | ---: | ---: |
| Exp/log/sigmoid/tanh numeric domain, 1/4/8/16 elements | 92 / 92 PASS | 8,556 | 17,112 |
| Tanh: every interval and adjacent boundary words, signs, tiny values and largest finite values | 153 / 153 PASS | 14,229 | 28,458 |
| Finite-domain total | 245 / 245 PASS | 22,785 | 45,570 |
| Separate tanh positive/negative infinity and canonical quiet NaN, 1/4/8/16 elements | 12 / 12 PASS | 1,116 | 2,232 |
| Combined declared scope | 257 / 257 PASS | 23,901 | 47,802 |

The 92-case fixed reference and case bytes are unchanged from the baseline run, which remains preserved as 88 passing and four failing cases. The 153-case population contains all 15 interval boundaries and their immediately preceding/following binary64 words, both signs, 16 interval interiors and extreme finite inputs. Both scalar and 16-element tensor paths are exercised.

`observed-standalone.json` records exact report, source, native and fixed-reference hashes. The companion tests and literal populations are in `tests/f64_unary_numeric92_v1`. The separate 12-case non-finite reference also passed all 11 original provenance checks, and the same HIA executable matched every original exact snapshot and Owner assertion. Arbitrary NaN payloads and signaling-NaN behavior are not qualified by that canonical-quiet-NaN population.

## Reproduction and limits

Run `compose.py --parent <complete-2859-source> --output <new-directory>`, then the repository's unchanged portable partitioner and image16 native builder. The companion native driver accepts an explicit identity file containing the expected complete-source hash, native hash and function count. This lets the integrated successor rerun the same comparisons without editing the comparison function.

The initial authoring form passed 21 values into a common evaluation block, exceeding the compiler's pinned limit of 16. Its source and rejected composer are retained in `source2859-tanh-z0-v1`. The accepted form evaluates constants within each selected interval block and keeps that compiler limit unchanged.

The qualified numerical profile is the fixed reference as executed here, matching Z0 HA. Numerical equality with other MKL CPU profiles, every possible F64 input, or all PyTorch operators is not claimed. The fixed oracle and environment were not altered to obtain the passing result.
