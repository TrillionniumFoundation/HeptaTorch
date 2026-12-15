# Original triangular autograd on the complete nested2371 parent

This package composes the original HIA triangular graph operator60011 into the
complete per-node nested/unary2371 source. The resulting source has2380
functions. It contains no Python numerical implementation, host ATen call or
replacement explicit-VJP entry.

The declared operator is the original F32, rank2-through4, signed-int64-diagonal
tril/triu graph node. It uses ordinary backward57, the original incoming-gradient
allocator and accumulator, graph ownership and public Tensor publication. Its
five complete HIA kernel bodies come from the original2314 donor. This package
does not broaden that finite dtype/rank or higher-order contract.

## Complete source proof

The composer reexecutes the entire2371 parent and all of its ancestors. Its
source proof also reexecutes the frozen original2314 autograd composer and the
independent2322 integrated donor over the exact2305 common source. The original
isolated2323 Int32 donor is admitted by the complete parent2360 proof.
Its complete source contains no60011 kernels. Kernel provenance is checked against
both complete2314 and2322 AD donors. The isolated2323 donor still supplies the
full direct-helper identity checks and remains subject to its complete parent
source proof. The original failed run49635537764 is retained; this correction
requires fresh complete source reconstruction and cold builds.

| Complete source | SHA256 |
| --- | --- |
| Original2305 common source | 9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572 |
| Original2314 AD source | 5b06e2ed1aaee991b194fd4c8ae0556ecd73105956cee06545ce96c27698c52b |
| Independent2322 integrated source | c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e |
| Entire original five-kernel file | c6fa37fedb8e31a370a4927452f9c0cce90f96a9c8669c62a071313c194a83d0 |

The final source changes six existing functions and adds nine:

| Contribution | Complete bodies |
| --- | --- |
| Original kernels | triangle60011_tensor, triangle60011_backward, triangle60011_context_valid, triangle60011_command, triangle60011_emit_response |
| Current fallback aliases | Entire current command, partial_apply_node, gradient_direct and partial_check_node, with only their declarations renamed |
| Existing wrapper changes | command, partial_apply_node, gradient_direct and partial_check_node use their complete original2314 wrapper bodies |
| Existing literal changes | scalar_previous_incoming_mark_preserve_targets and expm1_previous_incoming_describe receive the exact original60011 classifier extensions |

Removing the complete nine-function suffix and reversing all six changes must
recover every byte of the actual2371 parent. The2380 contribution must separately
reconstruct the entire original2314 source over2305 and reverse that complete
original source again. All2365 other current parent bodies remain unchanged.

The five existing generic graph hooks must equal the original2305 bodies before
the changes. A mismatch is an integration failure. The composer does not erase a
nested-dual policy to make the old operator fit. All twelve explicit current
dual/shared-gradient/lifetime policy roots remain byte-identical. There is no
session-family selector, hidden ua-family dispatch or selector field4088.

Twenty direct kernel helpers must match the complete admitted2323 donor and the
actual receiving implementation. Every original direct callable ABI remains
exact. The composer records entire transitive closures and every receiving-body
difference from the original2314/2323 donors. Complete parent recomposition binds
these differences; the report does not describe all transitive helpers as
unchanged historical code. All2380 functions receive the original SSA and full
native call checks, and no external dependency is added.

The no-gradient60010 kernel bodies, original I64 unary implementation, current
Int32 unary, factory, logical, fill, typed training and nested AD bodies remain
unchanged except for the six enumerated generic hooks. Each claim is scoped to
the source, not to numerical execution.

## Complete cold construction and admission

derive.py preserves the entire24654-byte2371 coordinator through nine exact
edits and a complete inverse. The derived2380 coordinator is25504 bytes with
SHA25615a2af6fd7d5c63173dbdf43df4cc5a86c4ecaf45e423e1533467874dd5c7822.
It first reconstructs the actual2371 source, then the new2380 source, and runs
both original complete partition/compile/link builds with fresh products.

tests/nested_options_triangle_ad_v1/binding.py preserves the entire16430-byte
2371 artifact reader through sixteen context-specific edits and a complete
inverse. The resulting reader is17078 bytes with
SHA256a61aba47a3d95dea25a2ee8633b4744bea35ef797f3de64a2ea3b613374587a7.
It admits only profile nestedtrianglead_2380, reconstructs the complete new
composer and all ancestors, checks every original process and artifact, derives
the actual unit count, and compares the complete two cold builds. It binds the
original compiler, input32/image16 linker ancestry and every source input.

The count edits use complete profile and call contexts. An old pinned SHA256
contains the digits2380 and must remain exactly unchanged; no global inverse
rewrites that pin.

Build with the pinned toolchain:

    python3.12 -I -S -B tools/current_runtime/nested_options_triangle_ad_v1/build.py \
      --compiler PINNED_STACK_MODULE_COMPILER \
      --linker PINNED_INPUT32_LINKER \
      --linker-image16 PINNED_IMAGE16_LINKER \
      --node NODE_EXECUTABLE \
      --output FRESH_APPLICATION --timeout 1800

Read back both complete builds:

    python3.12 -I -S -B tests/nested_options_triangle_ad_v1/binding.py \
      --application FRESH_APPLICATION --output FRESH_COLD_PAIR_REPORT

The workflow hia-nested-options-triangle-ad.yml executes all original source
preflights before reconstruction, eight new60011 source corruption controls,
both cold builds, all source/reader inverses and complete archived native byte
readback. A source or cold-build PASS is construction evidence only.

## Required same-image numerical work

The original906 AD inputs remain the required finite population:546 leaf,120
chain,120 branch and120 transpose cases, each attempting four backwards. Their
original input and seed bytes, entire actual-reference custody, complete
numerical/Owner predicates and physical raw replay must run on the new image.
The source package does not transfer the donor's results.

The same image also needs the original AD allocation/recovery and
saved-gradient corruption controls, original4944 forward plus12 fixed-budget
resource cases, backward-driven training48 and every receiving parent
regression. The original2366 forward image has a retained20MiB recovery failure;
this2380 construction does not close it or change its limit.

Mixed generic57 and typed217/221 graphs require explicit independent tests.
This package does not claim their numerical qualification, public I64 index
entry60012, higher-order AD, complete PyTorch coverage or a default runtime
switch. Actual status belongs in retained workflow reports.
