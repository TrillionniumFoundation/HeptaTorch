# F64 add/mul with two differentiable direct leaves

This independent successor composes exact current3147. It admits F64 rank 0–4, at most 256 elements, two owned direct leaves, and exactly equal shapes for add (1) and multiply (3). Shared identical parents retain two edges. Multiply records both original Saved operands, checks both versions before gradient work, and releases the original Saved rows through the unchanged runtime.

Five complete wrappers preserve the original binary, node validator, backward, tensor-row release, and graph-node release bodies as full aliases. All other parent functions and public command dispatch remain byte identical. The original add/mul numeric kernels are privately derived with one explicit checked-AD guard edit each. No Python computes expected tensor values or gradients.

The fixed 96-case Torch reference includes 84 both-grad same-shape cases, 8 unchanged single-grad route controls, and 4 broadcast observations reserved for a later extension. All 96 are retained. Actual capture completed 294 events, 270 backwards, and 12 expected Saved failures. New native numerical qualification is pending. This source draft has not yet passed full source admission or cold build.
