# Cumulative V23 public reproduction

The public entry is `reproduce.py`. It restores the pinned source and tools, applies V18 through V23, verifies complete source inverses, builds one fresh native executable, and runs the retained numerical, lifetime, wire and launcher gates on that executable. The original V22 fourteen-case observer remains at its original path.

There are 32 supervised phases with restored tools, or 31 when both pinned compiler and linker paths are supplied. V23 adds two source application phases and the six original tracked-view seed cases. The V22 finish function and all its original checks are unchanged.

## Run

From the repository root, choose a fresh output path:

```sh
make native-view-seed-reproduce \
  HT_VIEW_SEED_PYTHON=/absolute/path/to/python3 \
  HT_VIEW_SEED_OUTPUT=/absolute/fresh/output
```

The direct command is:

```sh
python3 -I -S -B tools/current_runtime/rankn_view_seed_r41_v1/reproduce.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/fresh/output \
  --timeout 1800 \
  --supervisor-children native
```

The output parent must exist. Python must use all three isolation flags and run without optimization. `--compiler` and `--linker` may be supplied together; both tools must match their fixed identities. The explicit `proc-stat` adapter remains available when the native direct-child enumeration file is missing. Process identity, cleanup, actual stream EOF and authoritative terminal checks remain mandatory.

## Product identities

| Product | Bytes | SHA256 |
| --- | ---: | --- |
| Native image | 15,028,224 | `d296a83d02a74b4d2bee424e1e274b7dfab0c48f54853763116e6ca56692b9e0` |
| Complete runtime | 13,104,918 | `b52c71bf16f637d6d6f61227baa7b12ec5cb9d8ca703c97db3428519d91862ae` |
| Manifest | 7,983 | `764daff596c99c92bc15bdb0808bc284073cc2c82c119545337a799a6901db48` |
| Thirteen-module client index | 1,649 | `749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813` |

The source has 42 units and 3,964 functions. The native executable has 32,063 external calls, leaving 705 slots under the unchanged 32,768 limit. Each source inverse covers 46 complete source/tool files. The V23 delta changes one complete function body and adds none.

## Preserved qualification

The entry runs original32 plus multiview8, F64 regression16, reduction6, self-multiply16, original complex32/64/16/72, original tracked-leaf6, original tracked-view6, actual-Torch seed-axis14, original numerical2130 plus protocol14, the paired-client example and six launcher controls.

The original V22 six-case seed safety driver still executes unchanged. Its four unchanged safety cases pass. Its two former three-axis refusal assertions are preserved as failures because those geometries are now accepted. The entry requires precisely these two original assertion failures, all six original lifetime/wire results, and both actual-Torch positive controls for the original geometries. It does not report the original six expectations as passing.

`ENTRY_BINDING.json` recovers the complete published V22 entry byte for byte. `LAUNCHER_BINDING.json` recovers the original launcher controller, retaining all six case bodies and acceptance assertions. `COMPLEX_BINDING.json` changes only complete native product identities and generation text and recovers the original complex qualifier. `FINISH_BINDING.json` is unchanged from V22 and preserves its explicit original4/6 plus positive2 summary. The original view qualifier and reference files are pinned without edits.

## Evidence and scope

Each actual invocation preserves reports, all source application and reverse reports, native build/manifest and all 43 build-process records, numerical observations, raw transport and replay files, accepted input bytes and nine physical fields, paired-client artifacts and outer supervisor receipts. A source/preflight check alone is not a full reproduction result.

This entry qualifies its admitted V23 domain and retained regressions. It does not claim a complete PyTorch implementation or promote a default runtime.

