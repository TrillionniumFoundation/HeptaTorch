# Dedicated public F32 MSE graph, explicit incoming edges

This package composes the complete admitted 3,602-function parent through the original 3,608 MSE source, the dedicated 3,617 graph core, the two incoming contribution hooks, and the two explicit edge calls. Every intermediate aggregate, original source gate and whole-source inverse is retained.

The VJP separately evaluates norm * (input - target) * grad and norm * (target - input) * grad. The first and second parent edges receive their own contributions even when both refer to the same tensor. Incoming ownership and dense layout follow the original gradient contract. Reduced scalar outputs keep actual broadcast-sized data capacity while their logical shape and AD scratch remain scalar.

The fixed public opcode, 192-case reference, all twelve observation fields, signed-zero/NaN rules and original comparison tolerances are unchanged. Full source admission grants no numerical qualification. The original 648-difference result remains preserved.

    python3 -I -S -B compose.py --parent /absolute/aggregate3602.hepta --output /fresh/source-output
