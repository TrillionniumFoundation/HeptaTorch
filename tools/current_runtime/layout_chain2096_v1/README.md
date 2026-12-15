# Combine typed view chains with the new layout operations

This constructor adds the unchanged expand225 helpers to the exact recovered
HIA2077 typed-autograd/view-chain source. The result has 2,088 functions. The
existing repeat226 builder then adds eight functions and compiles the complete
2,096-function program as one ELF.

The original expand composer still validates its exact HIA2019 source. This
separate constructor runs that full admission first, copies the complete ten
admitted helpers, and retains the entire HIA2077 dispatcher as their fallback.
It verifies all 2,076 other inherited function bodies byte for byte and proves
a complete inverse to the HIA2077 parent. It also checks that every direct
dependency has the same callable ABI. The one changed dependency body is the
HIA2077 AD-aware `rankn_descriptor_valid`; both exact identities are recorded.
No earlier numerical acceptance is inferred from these source checks.

```sh
python3 -I -S -B tools/current_runtime/layout_chain2096_v1/compose.py \
  --source2019 /absolute/complete2019/aggregate.hepta \
  --chain2077 /absolute/reproduced2077/add2077/aggregate.hepta \
  --output /new/expand2088
python3 -I -S -B tools/current_runtime/rankn_repeat_v1/build.py \
  --parent /new/expand2088/aggregate.hepta \
  --compiler /absolute/tools/stack-module-compiler \
  --linker /absolute/tools/generator-session-linker32 \
  --output /new/layout2096
```

Use `source2019_v1` and `typed_chain2077_recovery_v1` for the two exact parents.
The layout tests must execute against `/new/layout2096/native/heptatorch` with
its own build report. Original2077 regression must also execute on this same
ELF; a pass on the historical2077 executable does not validate the combination.
The two new layout opcodes retain their no-AD admission even though the same
program provides the older, separately bounded automatic-gradient opcodes.

The resulting program remains an opt-in CPU development candidate. Its source
composition, build, finite numerical tests, original regressions and full
PyTorch contracts have distinct recorded outcomes. Canonical/default runtime
selection and whole-PyTorch closure counts are unchanged.
