# ELU backward operand order and owned contribution layout

This successor repairs the immutable 994-function ELU component. The complete
candidate contains 995 functions. It changes three complete bodies and adds one
private layout helper; the other 991 bodies remain byte-identical.

The backward iterator now selects its phase with the incoming gradient before
the saved input. Graph operation 66 describes the resulting owned contribution
with its actual compact iterator layout, including the original dense-stride
and channels-last cases. The existing preserve-target allocation path also
includes graph 66, so a non-contiguous owned contribution has storage reserved
before backward executes. The general view-gradient reduction algorithm is
unchanged.

`project.py` checks the original component, each replacement, the complete
function census and the byte-for-byte inverse. The sealed aggregate is
`aeca91fa35bb1460c4378b0478b39cbf116451ee8ae109104e66c5a742093987`.
The private layout helper and backward body were recovered byte-for-byte after
an execution-environment reset; their physical SHA256 values are recorded in
`source-contract.json`.

## Qualification status

This commit preserves the repaired HIA source and its source contract. It does
not grant full numerical qualification. The earlier exploratory 480-case run
had no forward, root-gradient or retained-gradient mismatch, but the subsequent
strict full gate did not finish: two supervising processes exited with status
137. The first had completed the 720 focused cases and 512 of the original
1536 cases; the second stopped during installed-wheel custody before numerical
cases. The system kill reason was not observed. The independent backward OOM
gate also did not complete, so no allocation-refusal PASS is claimed.

The environment then reset, losing the unpushed temporary raw captures and cold
build files. `recovery-status.json` is an explicit status note, not a recreated
process receipt or a replacement for those raw captures. Strict custody,
complete matrices, resource controls and physical replay must run again in a
new persistent execution directory. Original component files and previously
published failures remain untouched. Full PyTorch rewrite completion is false.
