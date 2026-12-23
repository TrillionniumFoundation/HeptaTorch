# Cumulative V24 public reproduction

Use the public `reproduce.py` entry to restore pinned tools and source, apply the complete V18–V24 chain, verify the complete source inverses, build one fresh native executable and run all retained gates on that executable. The plan has 36 supervised phases with restored tools, or 35 when both pinned compiler and linker paths are supplied.

```sh
make native-leaf-selfmul-reproduce \
  HT_LEAF_SELFMUL_PYTHON=/absolute/path/to/python3 \
  HT_LEAF_SELFMUL_OUTPUT=/absolute/fresh/output
```

The direct command is:

```sh
python3 -I -S -B tools/current_runtime/rankn_leaf_selfmul_r41_v1/reproduce.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/fresh/output \
  --timeout 1800 \
  --supervisor-children native
```

The output parent must exist. Python must use all three isolation flags and run without optimization. Both tool paths may be supplied together; they must match the fixed identities. The explicit proc-stat adapter remains available when the native child-enumeration file is absent. Actual process identity, EOF, cleanup and authoritative terminal requirements remain unchanged.

## Product identities

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| Native image | 15,032,320 | 0e74f042d3d21aee2a0b9a11c8d7c946cb38bc70cebe7bba796ff814b0b06e50 |
| Complete runtime | 13,106,665 | e57ca5847fb9d2933957cc4711c291e003981176a345020c5a6ddaff2a7a70fb |
| Manifest | 7,986 | ef9f21f189388c45eab96c354f83dd9852379eb3379c59706ee3f77db03a886e |
| Thirteen-module client index | 1,649 | 749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813 |

The source retains 42 units and 3,964 functions. The executable has 32,067 external calls, leaving 701 slots under the unchanged 32,768 limit. The delta changes three existing complete function bodies and includes one whole-function placement; it adds no function. Each reverse transformation verifies all 46 source/tool files.

## Complete retained qualification

All V23 gates remain: original32 and multiview8, F64 regression16, reduction6, self-multiply16, complex32/64/16/72, tracked-leaf6, tracked-view6, actual-Torch seed-axis14, the explicit seed-domain transition, numerical2130 and protocol14, the paired example and six launcher controls. V24 adds all original leaf-self-multiply16 and computed-seed6.

The original six-case seed safety driver still runs unchanged. Four safety cases pass; the two former three-axis refusal assertions remain preserved failures because those geometries are now admitted. The entry requires those exact two failures, all six lifetime/wire results and both independent actual-Torch positive controls. It does not claim that all six original expectations pass.

ENTRY_BINDING.json recovers the entire published V23 entry; all V22 and V23 public input pins are retained. LAUNCHER_BINDING.json recovers the original controller with all six case bodies and acceptance assertions. COMPLEX_BINDING.json changes only the complete native products and generation text while recovering the original complex qualifier. FINISH_BINDING.json is unchanged from V22/V23.

The leaf16 qualifier, original driver, rational oracle and plan are pinned without edits. The computed6 controller and entire original Torch reference are unchanged. Preflight checks the full computed qualifier byte inverse to the original view qualifier. This public entry executes no Torch process.

Every actual run retains reports, source applications and reverses, cold-build metadata and all 43 build-process records, original observations, raw transport and saved-wire files, accepted input bytes and nine physical fields, paired-client artifacts and outer supervision receipts. Static derivation and preflight alone are not a full reproduction result.

This entry qualifies the stated V24 domain and retained regressions. It does not claim a complete PyTorch implementation or promote a default runtime.
