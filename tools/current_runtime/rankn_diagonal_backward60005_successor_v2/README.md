# HIA diagonal_backward60005 successor

This is a new complete HIA candidate derived from the published corrected2364 source. It does not inherit the earlier unsealed local diagonal candidate or any of that candidate's SOURCE, cold, native, or reference results.

The complete source has 2,379 functions. Six preserved author modules reproduce the entire 7,403,374-byte aggregate exactly. All 2,363 non-command functions from the corrected parent remain byte-identical, and the complete parent is recovered by the recorded inverse. The new ordinary public tensor operation implements zero allocation and diagonal scatter with signed offsets, two distinct normalized axes, right-aligned gradient broadcasting, and supported strided source reads across six CPU dtypes. Output Version0 remains a candidate pending direct official observation.

## Source validation

[root-source-review.json](root-source-review.json) records independent complete source reproduction and static typed checks of all 16 new/changed bodies, with a maximum of 15 block parameters. [root-entry-review.json](root-entry-review.json) verifies the three full native-consumer derivations and unchanged Owner/17-field helper functions. The independent V8 partition predicts 2,379 functions / 25,247 blocks / 102,837 instructions / 43 units; these are predictions until the original Python partition is actually executed.

The executable [source_gate.py](source_gate.py) checks all 49 source-lock inputs, whole parent preservation and inverse, all Python ASTs, 132 public coordinate recipes, then calls the original partition parser under the original supervisor. It requires the exact complete 43-unit manifest. This SOURCE stage does not compile or execute native product code or Torch.

Example after materializing this complete package into a fresh directory:

```sh
python3 -I -S -B source_gate.py --root "$PWD" --output "$PWD/source-execution-v2" --source-lock-sha256 5ea8870759f3669c11cdca09b50df4bb0feed084181f01b0037fbc8b3ab837fa
```

The first real SOURCE execution is pending. Its own cold build must use 43 objects plus one link (44 tools) and 135 complete artifacts. Native qualification requires a new support binding and own actual ELF; the native/pure consumers in this source package do not yet have that binding. Official diagonal comparison, automatic AD graph integration, and complete declaration qualification remain open. No previous cold or numerical result transfers here. Default800/15 and full contract0/2590,0/688,0/17 remain unchanged.
