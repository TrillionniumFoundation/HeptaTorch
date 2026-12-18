# F32 double-matmul admission on the complete FMA3351 source

This capsule retains the entire original two-function dtype admission change and all21 unchanged mathematical, layout and allocator bodies. Its only producer change is the exact parent identity: the current 3351 source with the corrected fused tanh VJP, 10970697 bytes / 2cc0ba052eac24f2438af023d54e08897d3cf2134efdbd2b56c4a8bba8ed3cef. The original producer, README and source index are preserved with an explicit complete inverse of the one parent-identity edit.

Only ranknf64double_inner and ranknf64double_inner_node accept dtype0 in addition to dtype4. Every other geometry, Saved, Version, retained/freed-state and incoming-reference condition remains identical. The FMA repair remains part of the parent; all3349 other function bodies remain byte-identical.

The frozen double16 population covers rank5/rank64, left/right/shared/two-inner graphs, and backward57/58. Actual independent native execution, the original fixed-Torch observations, all14 tensor fields and complete lifecycle checks are required. Source admission or paired native builds alone do not qualify the added domain. No default runtime or global qualification counter is changed.
