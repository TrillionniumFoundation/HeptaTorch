# Cumulative 2455 execution records

[same-image.json](same-image.json) joins five newly executed complete
differential suites on the exact 2455 executable. The original reports are in
`results/`. Each retains its native build and producer/reference identities.
The joiner checks all populations, controls, real allocation failures and
unchanged build inputs.

[native-cli-readback.json](native-cli-readback.json) checks the complete source,
native image and six composition stages through the unified launcher.
Source-only construction through that launcher independently reproduced the
same aggregate; all 18 launcher tests pass.

Graph regression and Current35 training have independent records. This group
does not transfer results from an earlier image. The
[builder documentation](../../tools/current_runtime/rankn_extensions_v2/README.md)
describes the compositions and explicit numerical profile.
