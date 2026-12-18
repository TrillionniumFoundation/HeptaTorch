# Original F32 tanh: integer Q60 integration and paired cold build

The original low-rank `tanhf` now calls the same three whole integer Q60 helpers used by the rank-N implementation. The parent is the R141 sigmoid-forward source; all its other 3334 functions are byte-identical. The source has 3338 functions and its full inverse reconstructs the entire parent.

The actual desktop process completed with exit 0 and complete 2190-byte stdout and empty stderr. Both cold builds compiled 29 units and produced 94 identical products. Source SHA256: 87e1f05669d240e05ad13cea678ecbf5ed7e5a3a0e7e9ecfb659675b6fd81755. Native SHA256: 6d81ed265984430b6caa14ad4445ac1b1261b73dc4967b134034f97800af57ac.

The producer regenerates all ten rational coefficients from tanh' = 1 - tanh^2, checks integer intermediate bounds, checks every SSA definition and call, and retains the whole original producer inverse. It uses a Q60 polynomial on the reduced interval followed by double-angle reconstruction and ties-to-even binary32 packing.

The separate actual 16-case native probe has completed with exit 1: eight ordinary backward cases pass, and eight partial-backward cases fail the unchanged complete Owner byte equality after the freed-graph error. Its full terminal is retained here. Actual Torch word comparisons are pending and no numerical qualification is assigned by this cold-build report. Full exceptional-value equivalence and the global PyTorch rewrite remain open.

A local preparation attempt failed before any process launch because its environment was offline. The exact failure disposition is retained; the successful desktop cold builds are a separately journaled scope.
