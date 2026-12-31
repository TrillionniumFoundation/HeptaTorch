# Original copy112 and fixed208 on genuine current110 CI output

This adapter runs the unchanged original copy112 and fixed208 workers against the native image produced by the same CI run's complete 65-child build and all64 machine/stack stage. It does not complete any historical H job and does not transfer an older image's qualification.

## Runtime interface

```sh
python3 -I -S -B tools/current_runtime/current110_copy_fixed.py \
  --repository "$GITHUB_WORKSPACE" \
  --package "$GITHUB_WORKSPACE/runtime/current110" \
  --native-report "$CURRENT110_CI_ROOT/native/result/REPORT.json" \
  --machine-report "$CURRENT110_CI_ROOT/machine/result/REPORT.json" \
  --family copy112 \
  --head "$GITHUB_SHA" \
  --output "$CURRENT110_CI_ROOT/copy112/result"
```

The fixed208 stage uses the same command with `--family fixed208` and a fresh `fixed208/result` directory. Each stage needs the actual outer observer's `OBSERVED_LIMITS.json` in its parent directory. Preserve the original 420-second whole-cgroup timeout, 4 GiB MemoryMax, Nice 19, no per-stage CPU quota, 330-second worker timeout, 30-second comparator timeout and each original 10-second native/replay timeout.

The shared `current110_api112/CI_ADMISSION.py` consumes genuine CI records and re-executes the original source checks, all64 object decodes, whole longest-stack computation and full link-request reconstruction. Its exact code identity is fixed in `FROZEN_INPUTS.json`. The adapter also checks all110 canonical source/client files before and after the run.

## Original cases and comparison

All eleven original input files are unchanged. Each executed plan changes only its `owner_path` to the checked-in original Owner observer; the complete forward/reverse text and the untouched case population are retained. This preserves copy112, its 448 raw version refusals, fixed208, every original warning/error comparison, all integer words, Owner cleanup and fresh byte-for-byte request/response/Owner replay.

The historical Torch 2.15 reports are fixed by complete bytes, together with their process, original launch/terminal, input, inventory and installation-readback records. All 320 case JSON records are checked against their original output inventory. Historical H paths in those records remain historical. The native worker does not import Torch or read the historical wheel arguments; the adapter records that those paths have not been re-materialized in CI.

`PASS_OBSERVATION` alone is not success. The original comparator must report all112 or all208 cases passed, with the complete fixed ordering and unchanged exact comparison flags. Failed process, observation, comparison and partial output records remain available.

## Pure controls

```sh
python3 -I -S -B tests/current110_copy_fixed/test_adapter.py
```

These controls read the complete archived references, verify the original functions and source pins, preserve unsafe integer plan values, and run the unchanged comparators on explicitly synthetic fixtures. Destructive fixtures change a value word, warning, Owner cleanup, wire replay, raw refusal, public-copy marker, population or order. Additional controls check physical-file identities and the new subprocess wrapper's real EOF and timeout behavior. The test script imports neither Torch nor NumPy and does not execute either original worker or native image.

The local executor was restored before this final package. All 37 local fixed inputs matched their exact byte identities, 12 Python files parsed successfully, and all 66 pure controls passed in 6.389 seconds with complete stdout and empty stderr. Neither original worker nor native image nor Torch ran in those controls. Both actual native comparisons and the shared all64 admission on the new CI endpoint still require CI execution. There is no full SOURCE or whole-PyTorch qualification claim.
