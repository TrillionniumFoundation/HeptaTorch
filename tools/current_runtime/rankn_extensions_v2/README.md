# Cumulative rank-N HIA runtime

The 2455 candidate combines read-only strided validation, argmin/argmax and typed
copying with rank-N rounding, mixed-dtype joins, legacy F64 repair and chained
strided autograd. Tensor computation runs in the native HIA executable. Python
composes source and invokes the native tools.

The builder applies six complete-inverse stages to the fixed 2414 aggregate,
binds every declared producer input, rechecks inputs at completion, and freshly
compiles 44 units with the image16 linker. Use the unified launcher with the
explicit `extensions2455` profile and an exact 2414 parent. Omitting the parent
reconstructs its historical ancestry and requires all three pinned tools.
Source-only construction requires the exact parent.

| Product | SHA256 |
| --- | --- |
| Source | `b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e` |
| Native ELF | `f8834c96f65d67bae52c71a3bb9ea92e12877e8ba1ab5a846539cc7e90afdacb` |

## Newly executed tests on this image

| Suite | Actual reference coverage | Native controls |
| --- | --- | --- |
| Rank-N rounding | 322 recipes, 12 retained views, 2,004 calls | 78 refusals, 6 real allocation failures |
| Mixed-dtype cat/stack | 658 cases: 591 successes and 67 reference errors | 37 controls, 6 lifetimes, 6 real allocation failures |
| Legacy F64 | 92 recipes, 368 calls, 68,960 elements | 12 protocol refusals, 92 stale rollbacks |
| Argmin/argmax | 766 recipes, 7,242 calls, 17,568 indices | 21 protocol refusals, 2 real allocation failures |
| Typed copy | 1,738 cases, 1,614,518 elements, 36 dtype pairs | 54 controls, 6 lifetimes, 6 real allocation failures |

The result joiner requires all five populations, actual native execution, one
source/image identity and one complete 44-unit build. The ELF has no dynamic
loader or dynamic section. Tensor execution does not load Python or Torch.

## Qualification scope

This candidate retains the measured quiet-NaN F64 trunc profile. Signaling-NaN
bits depend on reference math dispatch. The separate compatible-preserve module
must compose last and has its own exact image qualification records.

The original 3292 graph regression and Current35 training/optimizer execution
are separate requirements for the complete image. Previous image results retain
their original identities. Full PyTorch acceptance uses all 2590 frozen native
declarations, 688 derivative declarations and 17 subsystem contracts. Function
count is an implementation inventory rather than a completion ratio.
