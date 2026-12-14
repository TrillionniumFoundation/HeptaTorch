# Verify native F32 division

Use Python 3.12 with `-I -S -B` for native/readback scripts. The actual reference
collector launches the selected existing interpreter with `-I -B`, AVX2 and one
thread. Supply the fixed official wheel and an existing shared lock. It does
not install or modify the environment. All output paths must be new.

```sh
python3 -I -S -B tests/rankn_f32_division_v1/native.py \
  --binary /new/f32-division/native/heptatorch \
  --build-report /new/f32-division/native/build.json --output /new/division-cases
python3 -I -S -B tests/rankn_f32_division_v1/controls.py \
  --binary /new/f32-division/native/heptatorch \
  --build-report /new/f32-division/native/build.json --output /new/division-controls
python3 -I -S -B tests/rankn_f32_division_v1/collect_reference.py \
  --python /absolute/path/to/torch-env/bin/python \
  --wheel /absolute/path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --lock /absolute/path/to/shared-oracle.lock --output /new/division-reference
python3 -I -S -B tests/rankn_f32_division_v1/compare_reference.py \
  --execution /new/division-cases --build-report /new/f32-division/native/build.json \
  --reference /new/division-reference \
  --wheel /absolute/path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --output /new/division-comparison.json
python3 -I -S -B tests/rankn_f32_division_v1/controls_replay.py \
  --execution /new/division-controls --build-report /new/f32-division/native/build.json \
  --output /new/division-control-replay.json
python3 -I -S -B tests/rankn_f32_division_v1/parent_f32_regression.py \
  --binary /new/f32-division/native/heptatorch \
  --build-report /new/f32-division/native/build.json --output /new/parent-f32
python3 -I -S -B tests/rankn_f32_division_v1/parent_f32_regression.py \
  --replay /new/parent-f32 --build-report /new/f32-division/native/build.json \
  --output /new/parent-f32-replay.json
```

Complete comparison requires all 572 fixed pairs, 7,538 words, all frames/EOFs,
full physical Owner bytes and eleven output fields. A selected `--case-id` run
is a smoke result and cannot satisfy the complete comparison. The mathematical
oracle uses integer/rational division with explicit tie handling, independently
of HIA, Torch and host floating arithmetic.

`ieee_division.py` supplies a width-parameterized `divide_word(left,right,width)`
for future binary64 callers. The completed F32 collector retains its original
`oracle.py` source identity. Availability of width 8 does not grant any F64
implementation runtime qualification.
