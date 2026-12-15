# F32 triangular graph integration

This independent successor adds tril and triu to the existing low-rank F32
autograd graph. It is a HIA implementation compiled to the native CPU ELF. Python
collects evidence, composes source, invokes the compiler, and compares actual
observations; it never computes expected triangular values or a replacement VJP.

## Scope and remaining boundaries

The new wire entry is **60011**, and the recorded graph operation is also
**60011**. It accepts F32 tensors with rank 2 through 4. It applies the mask to
the last two dimensions, including batched tensors, full signed-int64 diagonals,
nonnegative strides, transposed layouts, zero strides, overlapping layouts,
storage offsets, and empty tensors. The output owns new contiguous Storage and a
new Version. The same entry also accepts a leaf without requires_grad.

When the source requires gradients, the output is a real graph node. Existing
backward opcode 57 traverses that node and accumulates its masked incoming
gradient into its parent using the existing gradient allocator and gadd.
Existing .grad object export, retain_grad, retain_graph, view edges, public
release, and graph ownership participate. No separate explicit-VJP command is
used as a substitute for graph integration.

F64, F16, BF16, Bool, I64, ranks above 4, and higher-order create_graph are not
admitted by this feature. The six-dtype, rank-2-through-64, no-AD forward entry
60010 remains byte-for-byte unchanged. This package does not join the separate
217 and 220 mixed-dtype graph families. It does not claim full PyTorch coverage.

## Exact source ancestry

The only admitted parent is the fully captured **2305-function** source:

| Identity | Value |
|---|---|
| Bytes | 7,184,627 |
| SHA256 | 9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572 |

compose.py adds five authored HIA functions and four complete fallback
aliases. The successor contains **2314 functions**. It changes only these six
inherited functions:

| Function | Change |
|---|---|
| command | Route the new 60011 wire operation. |
| partial_apply_node | Dispatch a recorded triangle node to the HIA backward loop. |
| gradient_direct | Admit raw first-contribution writes for this mask operation. |
| partial_check_node | Preserve the original preflight and check triangle metadata. |
| scalar_previous_incoming_mark_preserve_targets | Preserve first-contribution bits through existing accumulation. |
| expm1_previous_incoming_describe | Classify the new gradient contribution as owned, including branch merges. |

The composer restores the entire 2305 parent byte-for-byte by reversing every
change and removing the exact suffix. It proves function-name uniqueness,
complete call resolution, unchanged external dependencies, unchanged nonlisted
parent functions, and unchanged complete 60010 functions. It uses the pinned
original whole-function/SSA checker without modifying that checker.

The output is published through the existing publish_tensor mechanism before
finish_command. This matters because a generic tnew result is initially
temporary. The branch contribution is explicitly registered as owned; the
existing guard against accumulating into an invalid borrowed buffer is retained.

## Graph metadata and Version behavior

The node retains its existing live parent edge. Its action is stored at
descriptor byte 176 and its complete signed diagonal bit pattern at byte 184.
The existing incoming gradient is read from byte 160. No source or output
numerical value is saved because the backward mask depends only on geometry and
these two immutable parameters.

Consequently, this node does not invent an input-value or output-value Version
check. Original checks belonging to other operations in the graph remain in
place. Existing view refresh/rebase is invoked before graph construction.
Mutation, higher-order behavior, and graph combinations outside the exact
recorded population must not be described as qualified merely from this design.

The mask delegates to the unchanged 60010 signed-order helper. The backward loop
loads the incoming F32 bits, keeps selected bits, emits all-zero bits for excluded
positions, and calls the existing accumulator. Empty tensors skip the loop, so
the row/column division is never evaluated for an empty extent.

## Cold build and complete readback

Use fresh output directories:

    python3 -I -S -B tools/current_runtime/rankn_triangle_autograd_v1/build.py \
      --parent /absolute/path/to/exact2305.hepta \
      --compiler /absolute/path/to/stack-module-compiler \
      --linker-image16 /absolute/path/to/generator-session-linker-image16 \
      --output /absolute/path/to/new-ad-build

    python3 -I -S -B tools/current_runtime/rankn_triangle_autograd_v1/recheck.py \
      --build-report /absolute/path/to/new-ad-build/report.json \
      --output /absolute/path/to/new-ad-build-post-recheck.json

The builder derives the pinned original paired builder through enumerated,
fully reversible text changes. It proves the complete native compile/link and
hash helper bodies unchanged. Both builds compile all 42 units and link all
fresh objects. All 133 products in each build are compared, including source,
objects, diagnostics, link request, toolchain copies, and the ELF.

The rechecker regenerates the whole source, repeats the complete-parent inverse,
reads every bound original input, validates both native process censuses, checks
all original input/stdout/stderr identities, and rereads all products and
coordinator receipts. A build-only PASS is not numerical qualification.

## Independent actual-reference and native gates

tests/rankn_triangle_autograd_v1/cases.py fixes **906 inputs** before actual
reference execution. Their canonical population SHA256 is
0e0f7cc4338b05ab54782e4efcbcea69c72af4161f7d9cb2d85993b72d88da38.
There are 546 leaf, 120 chain, 120 branch, and 120 transpose cases. Each attempts
four backwards with retain_graph values true, true, false, false. Input and
seed bytes include signed zero, subnormals, infinities, and NaN payloads.

The actual collector uses the repository's fixed Linux x86-64 CPython 3.12 /
Torch 2.15.0+cpu wheel and complete installed-member admission. It records
original raw Storage, logical projections, graph identities, .grad objects,
and every actual backward outcome. It does not infer numerical expectations
from a Python mask. Its private-environment supervisor is still required to
bind complete Python support before and after execution.

    /absolute/private/python -I -B tests/rankn_triangle_autograd_v1/reference.py \
      --wheel /absolute/path/to/original-fixed.whl \
      --output /absolute/path/to/new-actual-reference

    python3 -I -S -B tests/rankn_triangle_autograd_v1/reference_rows.py \
      --reference /absolute/path/to/new-actual-reference \
      --output /absolute/path/to/new-reference-readback.json

    python3 -I -S -B tests/rankn_triangle_autograd_v1/native.py \
      --runtime /absolute/path/to/new-ad-build/native-first/heptatorch \
      --build-report /absolute/path/to/new-ad-build/report.json \
      --reference /absolute/path/to/new-actual-reference \
      --output /absolute/path/to/new-ad-native

    python3 -I -S -B tests/rankn_triangle_autograd_v1/replay.py \
      --native /absolute/path/to/new-ad-native \
      --runtime /absolute/path/to/new-ad-build/native-first/heptatorch \
      --build-report /absolute/path/to/new-ad-build/report.json \
      --reference /absolute/path/to/new-actual-reference \
      --output /absolute/path/to/new-ad-replay

--capture-only is an explicit development alternative to --reference in the
native collector and replay. It records real native execution and physical
ownership, but cannot produce an actual-Torch differential PASS. A captured
record is not silently promoted when a reference appears later.

The native gate reads all 84 descriptor words from the real child Owner,
independently decodes complete Storage and Version relationships, compares
public metadata and every logical byte to that decode, exports actual gradient
objects, releases every exported reference, and verifies an empty Tensor owner
population after each case. Failed protocol frames retain complete before/after
Owner bytes and require exact rollback. Replay executes neither HIA nor Torch;
it rebuilds the original requests and reads all original responses and complete
Owner blocks.

At introduction this package has paired cold-build and native development
evidence. Actual numerical qualification, ancestor regression, new AD resource
exhaustion/recovery, and composition with the independent indices successor
remain separate gates. Their status must be taken from retained execution
reports, not from this implementation document.
