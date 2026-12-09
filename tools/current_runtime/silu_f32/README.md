# Bounded native F32 SiLU successor

This isolated successor adds command 3 / unary selector 65548 and graph operation
69 to the exact actual1009 source. The initial source has 1,015 functions: five
original function bodies change at declared sites and six names are added. The
entire actual1009 source must be recovered byte for byte, followed by its complete
original800 source ancestry. The canonical application and the frozen1009 image
are not changed.

The native forward uses x / (1 + exp(-x)). The backward preserves the fixed CPU
kernel's operation order, (dy * sigmoid) * (1 + x * (1 - sigmoid)). The existing
stable sigmoid helper is deliberately not used because its negative-input
reordering is a different numerical path. The output layout uses the already
verified native unary layout helper, and the first-order graph uses the original
owned contribution and view accumulation machinery.

The target declaration commit and the actual official wheel build commit remain
distinct. Their identities and the tolerances are fixed in oracle-contract.json
before native numerical measurement. Ordinary finite values use relative
tolerance 2e-6 and absolute tolerance 2e-7. Nonfinite classifications must match,
infinity and zero signs are checked, and all raw words are retained. NaN
payload/sign bytes are observed but are not claimed as bitwise identical in this
bounded initial contract. A later failure must be repaired in native source or
left failed; the tolerances must not be expanded after measurement.

Current status: native source implementation in progress. No successful build,
live numerical qualification, or complete PyTorch declaration closure is
claimed by the presence of these files. Original failures and source versions
are retained when a successor is needed.

The source oracle anchors are complete fixed PyTorch Activation.cpp files,
retained under upstream/. PyTorch's BSD-style license and notice remain in the
repository's third_party/pytorch/ directory. The formulas are implemented in
native HIA and do not call Torch, Python, libm, or a host implementation at run
time.
