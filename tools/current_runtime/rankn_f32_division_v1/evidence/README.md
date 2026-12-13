# Original division execution records

`qualification.json` indexes the actual source, two complete cold builds,
572-pair native/reference comparison, 33 refusal controls, five retained-view
calls, real OOM/small-request recovery and unchanged 496-case F32 parent gate.
All scope limitations remain explicit in those original reports.

`archive.json` identifies every regular member, original size/mode and SHA-256
of the seven ordered 2 MiB parts of `original-records.tar.xz`. It includes complete cold-build inputs and streams,
all raw native traffic and full Owner CAS, all seven original reference files,
controller stdout/stderr, reports and exact executed/checking source files.
The official Torch wheel remains the same separately supplied external input.

```sh
python3 -I -S -B tools/current_runtime/rankn_f32_division_v1/evidence/restore.py \
  --output /new/restored-division
python3 -I -S -B tests/rankn_f32_division_v1/compare_reference.py \
  --execution /new/restored-division/native \
  --build-report /new/restored-division/cold1/build.json \
  --reference /new/restored-division/reference \
  --wheel /absolute/path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --output /new/restored-comparison.json
```

Restoration validates every member byte and mode. The subsequent pure comparison
reads all native frames, Owner bytes, process streams and reference records;
it executes neither the native application nor Torch. The accompanying restored
comparison and control/parent replays record the actual archive round trip.
