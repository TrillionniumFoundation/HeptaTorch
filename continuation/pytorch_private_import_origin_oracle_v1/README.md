# Exact frozen CPU import-origin repair

The prior canonical CPU job built and installed the frozen-source wheel and executed Torch import, then failed the private-module-file check. The failure report did not retain the offending module name.

The pinned PyTorch source registers `torch.classes` and `torch.ops` as instances of `_Classes` and `_Ops`. Their class-level `__file__` values are virtual namespace sentinels. The previous scan resolved those sentinels as disk paths. This successor checks the exact registered objects, owner classes, sentinels, loader metadata, and complete frozen owner-file bytes before classifying these two objects as synthetic namespaces. All other imported Torch files must remain in the private installation. The stopped reader additionally joins every ordinary import to the complete verified wheel-member roster.

The original frozen source commit, recursive Git/source checks, dependency freezing, CPU build settings, full wheel installation checks, process budgets, independent stopped readback, and bounded evidence retention remain. Nineteen original nonprogram inputs are unchanged; the fixed runtime has 25 inputs and 9 Python files. The original failed workflow remains intact.

`complete-source-derivation.json` records the full inverse transformations. This source package does not claim a successful new CPython run, CPU build, Torch identity result, HIA numeric qualification, or complete PyTorch compatibility. The actual successor workflow is `.github/workflows/hia-pytorch-frozen-source-cpu-private-imports.yml`.
