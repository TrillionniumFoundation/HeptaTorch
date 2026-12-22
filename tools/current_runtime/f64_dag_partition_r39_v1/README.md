# F64 union: five-function DAG repartition

This source-only increment applies to the 38-file F64 candidate reproduced by [the preceding source package](../f64_joint_partition_r39_v1/README.md), published in commit c46a2b15e71a5c464488fc09afdc97a4e9613296.

It relocates five complete HIA functions across six compilation units. All 3,878 complete function bodies and the runtime source remain byte-identical. The compilation-unit dependency graph stays acyclic, all 14 existing build limits remain unchanged, and the source cross-unit call count decreases from 32,643 to 32,626 (142 entries of the 32,768-entry table remain).

## Reproduce

First reproduce the preceding F64 source package. Then run:

```sh
python3 apply.py --base /absolute/path/to/f64-candidate --output /absolute/path/to/absent-dag-candidate
```

The output parent must already exist. The command checks the exact prior manifest, runtime, builder, inspector and all unit bytes before creating a new 38-file candidate. It checks every relocated function digest, the resulting dependency graph and budgets, and reconstructs all prior core units in memory for byte comparison. Existing output is refused. No compiler or PyTorch import is performed by this replay.

## Evidence and scope

`validation/search.json` records the bounded whole-function search, including capacity and cycle rejections. `validation/moves.json` preserves the three accepted search steps; `validation/units.json` records every unit before and after the moves. `candidate-manifest.json` pins all resulting unit files.

The search reports a local improvement; it does not establish an optimal partition. Native qualification is separate from this source replay. All 17 global rewrite gates remain HOLD, defaults are unchanged, and full PyTorch equivalence is not asserted.
