# Half integer conversion and backward error increment

This package applies two complete HIA function changes to the exact assembly from the published `lowrank_half_real_cast_candidate_r47_v1` package (the 15-body candidate). It preserves all 28 client files. It does not replace a current development client or select a new default profile.

## Recorded result

The original 318-case observer, original strict comparer, complete Owner checks and complete native wire replay were retained. The intermediate 16-body image admitted twelve float16/bfloat16-to-integer conversions but still returned the wrong backward exception. The seventeenth body fixes that error route. The same 318 population now has **94 matches and 224 mismatches**, compared with 82 matches before this error fix. All twelve target cases match every original field; all other 306 observations are unchanged. There are no matching-case regressions.

Target case IDs are 2412, 2415, 2418, 2421, 2424, 2427, 2430, 2433, 2436, 2439, 2442 and 2445. Their six targets are bool, uint8, int8, int16, int32 and int64. They use shape [6], detached conversion outputs and an explicit, valid seed with the same dtype and shape. No claim is made for untested integer backward inputs, tracked complex/float8 casts or half views.

The actual original 64 object compilations plus link succeeded. The actual 318 process exited 1 because 224 cases still differ. All three native batches and three full replays terminated cleanly: 105,175 frames and 1,891 Owner reads. Those raw artifacts remain at their original host paths with a complete identity index in the archived report; they are **not included or claimed uploaded in this package**. The full comparison records, original reference observations, original controls and process receipts are included as lossless XZ/Base64 records.

## Run the portable source and record verifier

```sh
python3 -I -S -B tools/current_runtime/lowrank_half_integer_backward_r47_v1/apply.py \
  --base-assembly /absolute/path/to/half15/candidate/assembly \
  --output /absolute/path/to/new-half17-output
```

Use a fresh output directory. The declared verifier budget is 300 seconds and 2 GiB, matching the original record collector. Native observation retains its original 1,200-second/4-GiB budget; the cold build retains 600 seconds/4 GiB. No execution limit is increased.

The command validates every package member, every input and output byte of the 82 sources and two 14-file client trees, complete two-function forward and reverse transforms, all original 14 static limits and the complete 64-unit graph. It independently verifies the narrow integer rejection body and reruns the original strict comparison on the immutable recorded observations. It runs no compiler, native executable or Torch. A successful record verifier does not constitute a new SOURCE admission or full PyTorch qualification.

## Source boundary

`half_cast_admit` adds the detached integer result route from the preserved intermediate candidate. `dtype_backward_admit` selects error 12 only for an explicit valid same-shape/same-dtype seed on a valid untracked integer or bool leaf that owns its root. It retains all old blocks except the one dispatch edge and adds no descriptor or gradient writes. Other cases keep their original paths.

The package records the complete original before/after function bodies, required imports, full manifest inverse and all source/client identity tables. It preserves the original 15-body and 16-body failures, the actual 17-body partial result and the earlier preparation failures. The source delta is isolated from the root's query, transpose and accumulator work.
