# Dedicated public F32 MSE graph core

This component replaces the arithmetic-composition MSE graph with a dedicated two-parent node. It retains the existing public opcode 60121 and fixed 192-case matrix.

The forward path preserves the admitted subtraction, square and reduction arithmetic. Reduced results receive actual data capacity max(1, broadcast_numel) * 4, while scalar geometry, owner span and AD scratch remain one F32 element. The backward path computes norm * (input - target) * grad and norm * (target - input) * grad separately, retaining each input through the original Saved mechanism. Whole original function inverses and the original source, call, DAG, SSA and block-argument gates remain required.

The 3,617-function source core still requires the incoming-owned and first-write graph hooks before native and numerical qualification. The original 648 observed differences are retained. Source admission grants no numerical result.

Reproduce from the complete pinned 3,608 parent:

    python3 -I -S -B compose.py --parent /absolute/aggregate3608.hepta --output /fresh/output
