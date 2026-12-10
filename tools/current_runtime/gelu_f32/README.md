# Bounded native F32 GELU source

This directory adds the F32 GELU calculation and automatic differentiation paths for approximation modes `none` and `tanh`. The source is sealed and its mathematical model and strict reference observations have passed the recorded gates below. A GELU native executable has not yet been qualified.

## Exact source identity

| Role | SHA256 |
| --- | --- |
| Complete 1106-function HIA aggregate | `5cd5f4b31514b786a8ad1ef92bb0c2eab5eeede167741fb47e375dfe4809b7e0` |
| Source project | `8d48baf306ce200b2242a8dd8c16b9e1f1915cc8bf3f292973dbbe0190e4e3ca` |
| Source contract | `c7390bdb49e39a25c3979fe32d69d65422eceb2efd2ce4e1584c9dbc0bc1f700` |
| Exact 1083-function parent | `c17b578ffcb56e2895efc4e54c88226499d9a4ce3c2fdc5a525b8240696ff214` |
| Executed 1102-function mathematical model | `efd42bd03f59ccaa6c53e1cb4301f7e9231218f10de3e1559cd18d58b130eb03` |

The sealed contract binds 35 complete local source inputs and is the 36th sealed source role. This README and NOTICE document those frozen bytes without changing the contract. The component adds 23 functions, including 19 mathematical functions, two tensor paths and two complete dispatch aliases. Six existing integration functions change, with complete byte inverses to the original parent and the original 800-function source.

The wire command is `(3, 65559, input_handle, approximation_enum)`. The enum is 0 for `none` and 1 for `tanh`; unsupported enum values are refused before view-history refresh or allocation, including empty inputs. The graph operation is 80. The forward path retains the original pointwise layout and early view-history refresh. The backward path uses the retained incoming-gradient layout and actual gradient accumulation machinery. The Saved input and mode remain covered by the complete source contract.

## Executed evidence and its limits

The source seal recovered the complete original 800-function source from 788 bound source inputs. Local source controls executed 223 distinct corruptions and 446 production-reader refusals, including all 143 parent controls and 80 GELU controls. They also checked all 29 changed or added function interfaces and 1,640 shared membership assignments. The additional inherited 111 source controls were not re-executed by this local component preflight.

The original strict reference contains 5,442 specifications: 5,430 successful cases and 12 invalid-approximation refusals. The v2 integer HIA model compared all 97,004 GELU output and direct-gradient F32 words exactly, including signed zeros, infinities and NaN bits, plus all 10,860 output/direct-gradient layouts. It uses the original interpreter AST and only descriptor/memory primitives; arithmetic is performed by the actual integer HIA function bodies. No host floating-point or libm substitute computes the modeled runtime results.

All 19 component mathematical bodies equal the executed v2 model bodies byte for byte. The source emitter uses fixed primary-source constants and reconstructs all three mathematical source files exactly; that source-generation use of numeric constants is separate from the integer-only runtime model.

The failed v1 model remains preserved: 24,516 GELU output/direct-gradient word mismatches and 2,518 standalone-primitive diagnostic mismatches were recorded. The v2 model retains 19,032 standalone Torch erf/tanh diagnostic differences. Those standalone primitives use a different implementation from the internal GELU functions and are not counted as GELU acceptance predicates.

The original v2 report also retains its shape-based counter of 71 apparent oneDNN-eligible cases. A separate complete-source audit corrects that label: the frozen strict initializer unconditionally sets `torch.backends.mkldnn.enabled = False`. The observations use the pinned ATen CPU / AVX2 / one-thread deterministic configuration. This source audit is not a new runtime dispatch trace, and no oneDNN implementation is claimed.

A second complete strict reference execution re-observed every original successful row field for field, including 5,430 first and 5,430 repeated backward observations. It additionally records 86 lifecycle cases, four resource reference cases, the 12 original approximation refusals and 22 explicitly bounded non-F32 refusal specifications. Both strict runs retain all 11 provenance checks and all 12,567 installed members before and after.

The separate `gelu_f32_qualification_v2` package has passed source controls and source admission only: 357 negative controls, 16 complete framework inverses, 48 source-tamper refusals and the full 1106-to-800 source inverse. Its first source attempt is retained; the original framework template omitted one final LF and the complete inverse correctly rejected it. V2 changes only the declared framework derivation and its input contract, leaving the runtime gates and expected observations unchanged.

The independent review re-read all original records, rechecked all 1106 function scopes and interfaces, re-executed the source corruptions and qualifier source controls, and recovered the full original source chain. It did not execute a compiler, Torch or a native candidate. Its report SHA256 is `9c73fe4394c98faa310b68b9b9c0da18379557de80d8c7ce0caba0e64d141ac1`.

The native main gate is designed to check two actual leaf-gradient backward transactions per successful row, complete physical and logical data, metadata, aliases, Owner audits and unchanged input storage. It also compares the first leaf-gradient words with the independent direct contribution. Fresh direct-gradient metadata is covered by the mathematical model; the native main gate does not separately publish that intermediate tensor.

## Pending qualification

A newly composed candidate must pass its own complete source admission, original compiler/linker and two physically independent cold builds, then all native matrix, refusal, lifecycle and actual Linux allocation-pressure/recovery gates, followed by the complete pure reader. No result on another aggregate or executable is transferred. The bounded F32 work does not establish a full PyTorch rewrite or global equivalence between the target and the oracle commits.

## Sources and notices

See [NOTICE.md](NOTICE.md) and the complete originals in [upstream](upstream). The glibc scalar erff/tanhf files retain their original CORE-MATH copyright and permission notices. The glibc expf implementation and exp2f data/table retain their LGPL-2.1-or-later notices and the full [COPYING.LIB](upstream/glibc-COPYING.LIB). SLEEF and PyTorch source files retain their original complete text and copyright notices. The source contract pins every included original file.
