# Complete original Sum32 on the common2019 image

This independent package executes the complete original Sum32 regression: all 32 cases, all 626 fixed reference events, every original SumCase comparison, the complete Owner observation path, and every original native transport/EOF predicate.

The source basis is commit `f08fb9678c61be0d9a4ca536cda6ae8ba4a93de0`. No frozen source is edited. The entire original `tests/current_runtime_legacy/sum32.py` becomes `worker.py` through exactly two substitutions: the new build helper filename and its complete SHA-256. The complete inverse is checked before each run. All original helper bodies other than that precise helper-loading statement in `main` remain byte-identical.

The whole original `Fixtures.shared` and `qualify_sum32` bodies are retained byte for byte in `fixture_gate.py`. The unchanged baseline fixture restorer and the original complete legacy-source proof run before shared-reference restoration. All 113 shared archive files, their 47,548,385 payload bytes, modes and hashes are required.

## Complete current build admission

`build_bridge.py` invokes the unchanged, fixed common2019 build reader with SHA-256 `14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5`. It verifies every one of the 117 current artifacts, all retained 213/214/215 child images, and the complete prior ancestry and whole-source inverses. The coordinator repeats that full physical admission after execution and requires exact equality. The execution ELF, HIA source and actual build receipt are independently copied and re-read in full; the original observer admits their complete hashes.

Fixed source: `0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`.

Fixed ELF: `babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c`.

2019 functions and 37 translation units identify this image. They are not PyTorch operator-coverage counts.

## Commands

```bash
python3.12 -I -S -B tests/common2019_originalsum32_v1/source.py \
  --output /absolute/new/source-inverse.json

python3.12 -I -S -B tests/common2019_originalsum32_v1/run.py \
  --build-directory /absolute/qualified2019/native \
  --expected-build-sha256 ACTUAL_COMPLETE_BUILD_JSON_SHA256 \
  --output /absolute/new/originalsum32
```

`--prepare-fixtures-only` restores and checks the complete frozen fixtures without running the native image. Its result is explicitly `PREPARED_ORIGINAL_FIXTURES_NOT_RUN`.

The original Sum32 contract uses a fixed historical reference and explicitly requires `Torch_executed = false`. This package preserves that contract. It does not borrow a previous numeric PASS, claim fresh Torch execution, or claim full PyTorch compatibility. Native qualification is pending until all 32 actual cases, 626 events, 32 native EOFs, the original final qualifier, and full before/after build custody have succeeded in the new execution.

