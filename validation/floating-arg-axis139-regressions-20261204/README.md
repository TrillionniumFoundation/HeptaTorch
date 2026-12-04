# Native139: unchanged legacy regression closure on850

All six legacy numerical suites completed on the same850 ELF as the floating matrix: product648, extrema1296, integer arg1384, integer scan668, count_nonzero1064 and logical3648. The total is8708 legacy cases plus2400 new floating cases. All11 locked oracle checks passed in every numerical/resource report.

Fifteen additional actual OOM controls passed: product2, count7, integer arg2 and integer scan4. Together with the first commit this is25 actual allocation-shortage controls. Unknown commands134/135/137 were checked in18 requests on both the actual848 parent and850 candidate: all response bytes matched and each full owner remained unchanged.

The original numerical, refusal and resource assertion functions are reused without edits. Profiles that pin the previous shared kernel retain those pins; the new successor entry explicitly binds the entire848-to850 projection before invoking the original assertions. No original profile is relabelled as admitting850.

The first outer regression launcher passed two extra CLI options to the old product/extrema entry points. Those two invocations exited2 during argparse, before native execution. Their stderr and failed runner result are preserved under legacy-v1. Corrected-v2 uses the unchanged published interfaces, passes both complete matrices, and binds the new source/build before and after. No native assertion was weakened.

This archive contains all legacy requests, responses, owner snapshots, reports and logs. The first commit's separate archive contains the native build and new floating matrix/10OOM; it is referenced by SHA in summary.json. Every member of this archive was read back and verified.
