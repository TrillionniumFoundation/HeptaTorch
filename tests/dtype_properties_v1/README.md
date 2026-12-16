# Independent actual public dtype-property reference

This directory defines 329 observations: seven members on each of the 47 actual
public dtype singleton objects in the fixed private Torch installation.
`cases.py` contains only names, identifiers and requests. Neither the actual
writer nor its pure reader reads HIA source, a numerical table, source-model
outputs or a saved expected-result table.

The delivery has not executed Python, Torch, HIA or a native compiler. Actual
reference outcomes and native qualification are pending. Public acceptance
remains **HOLD**.

## Files and roles

| File | Role |
| --- | --- |
| `cases.py` | Complete 47-by-seven requests with no expected values |
| `reference.py` | Actual private-Torch writer, one member read or method invocation per request |
| `reference_rows.py` | Pure validation and ABI encoding of every raw actual outcome |
| `collect.py` | Original process supervision, full custody and independent pure replay |
| `common.py` | Eight complete unchanged original byte, process and map definitions |
| `upstream.py` | Original 15 source pairs plus 23 complete property/trait source pairs |
| `upstream-source-agreement.json` | Exact complete identities at both upstream Git commits |
| `reference-contract.json` | Input names, source/wheel pins and custody requirements |
| `source-edits.json` | Whole source inverses and fourteen complete input identities |
| `check.py` | Pure complete source and interface preflight |

The original upstream gate remains intact. The new capture contains 76 physical
complete files, 38 equal pairs and 34 distinct upstream paths. Four paths are
deliberately present in both the original and added groups.

## Fixed actual reference

Use the official CPython 3.12 CPU wheel:

- Version: `2.15.0+cpu`.
- Wheel Git: `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
- Source contract Git: `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`.
- Filename: `torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl`.
- Complete wheel bytes: `209530490`.
- Complete wheel SHA-256:
  `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.

The writer verifies the whole original wheel/member/private-interpreter
population before and after observation: all 12,567 immutable wheel members,
751,277,549 immutable member bytes, installed modes, copied Python/dependency
files, unique single-link private inodes and the fixed copied manifest. It
also verifies the actual imported package, extension, version and distribution
metadata. The collector checks every complete mapped library in both actual
process maps, including `_C`, `libtorch_python`, `libtorch_cpu` and `libc10`.

The child holds the original exclusive private lock before any Torch import.
The original supervisor records actual argv, PID, both full streams, both EOFs
and exact owned cleanup. The observation budget is 180 seconds; the upstream
supervisor source is unchanged.

## Complete private preparation

Reuse the complete established preparation step from the frozen workflow
`.github/workflows/hia-public-dtype-reference.yml`, Git blob
`7367eb328863bd1eaf87ecd2be12ec77525288fe`. Below is that entire step with
only the temporary-root name changed to `hia-dtype-properties`. All locked
resolution, pip reports, dependency verification, wheel verification, private
copying and post-copy predicates remain. It creates a fresh installation.

~~~yaml
      - name: Prepare and verify every private Python support file, locked dependency and original wheel member
        run: |
          set -euo pipefail
          evidence_root="$RUNNER_TEMP/hia-dtype-properties/evidence"
          mkdir -p "$evidence_root"
          python3.12 -m venv --copies "$RUNNER_TEMP/hia-dtype-properties/reference"
          oracle_python="$RUNNER_TEMP/hia-dtype-properties/reference/bin/python"
          oracle_url="$(python3.12 -I -S -B -c 'import json; w=json.load(open("compatibility/pytorch-oracle-lock.json"))["oracle"]["wheel"]; print(w["url"]+"#sha256="+w["sha256"])')"
          oracle_filename="$(python3.12 -I -S -B -c 'import json; print(json.load(open("compatibility/pytorch-oracle-lock.json"))["oracle"]["wheel"]["filename"])')"
          "$oracle_python" -I -B -m pip download --disable-pip-version-check --no-cache-dir \
            --no-deps --require-hashes --dest "$RUNNER_TEMP/hia-dtype-properties/wheels" "$oracle_url"
          "$oracle_python" -I -B -m pip install --disable-pip-version-check --no-cache-dir --no-compile \
            --dry-run --ignore-installed --only-binary=:all: \
            --report "$evidence_root/complete-reference-resolution.json" \
            "$oracle_url" -r compatibility/pytorch-reference-requirements.txt
          python3.12 -I -S -B tools/strict_private_reference_v1/dependencies.py plan \
            --resolution "$evidence_root/complete-reference-resolution.json" \
            --requirements "$evidence_root/complete-reference-dependencies.lock" \
            --output "$evidence_root/complete-reference-dependencies.json"
          "$oracle_python" -I -B -m pip install --disable-pip-version-check --no-cache-dir --no-compile \
            --no-deps --require-hashes --force-reinstall \
            --report "$evidence_root/pytorch-install.json" \
            -r "$evidence_root/complete-reference-dependencies.lock" "$oracle_url"
          "$oracle_python" -I -B -m pip check
          "$oracle_python" -I -B tools/strict_private_reference_v1/dependencies.py verify \
            --plan "$evidence_root/complete-reference-dependencies.json" \
            --prefix "$RUNNER_TEMP/hia-dtype-properties/reference" \
            --output "$evidence_root/reference-import-before.json"
          "$oracle_python" -I -B tests/layout_extensions_v1/oracle.py \
            --wheel "$RUNNER_TEMP/hia-dtype-properties/wheels/$oracle_filename" \
            --install-report "$evidence_root/pytorch-install.json" \
            --output "$evidence_root/oracle-before.json"
          
          root="$RUNNER_TEMP/hia-dtype-properties"
          python3.12 -I -S -B tools/strict_private_reference_v1/prepare.py \
            --installed-prefix "$root/reference" --wheel "$root/wheels/$oracle_filename" \
            --output "$root/private-reference" --manifest "$evidence_root/private-copy-manifest.json" \
            --report "$evidence_root/private-preparation.json"
          "$root/private-reference/bin/python3.12" -I -B tools/strict_private_reference_v1/dependencies.py verify \
            --plan "$evidence_root/complete-reference-dependencies.json" --prefix "$root/private-reference" \
            --output "$evidence_root/private-dependencies-before.json"
          "$root/private-reference/bin/python3.12" -I -B tests/rankn_float_copysign_v1/reference_environment.py \
            --prefix "$root/private-reference" --wheel "$root/private-reference/pytorch-reference-wheel.whl" \
            --copied-manifest "$evidence_root/private-copy-manifest.json" \
            --output "$evidence_root/private-environment-before.json"
~~~

The source checker also requires that complete original workflow at its pinned
path. Use a complete checkout of the source closure, including every ancestor
in the property source contract and every reference support input.

## Source gate and fixed source capture

Run from the repository root on Linux x86_64 with CPython 3.12. Each output is
fresh; previous observations are not overwritten.

~~~sh
dtype_root="$RUNNER_TEMP/hia-dtype-properties"

python3.12 -I -S -B tests/dtype_properties_v1/check.py \
  --output "$dtype_root/evidence/source-preflight.json"

python3.12 -I -S -B tests/dtype_properties_v1/upstream.py \
  --output "$dtype_root/evidence/upstream-source"
~~~

Source capture retrieves every complete file from its exact raw Git URL at
both immutable commits, checks bounded EOF and whole SHA-256, saves all bytes
and reruns the complete original and added readers.

## Collect all actual observations

After preparation and source capture:

~~~sh
dtype_root="$RUNNER_TEMP/hia-dtype-properties"

python3.12 -I -S -B tests/dtype_properties_v1/collect.py \
  --prefix "$dtype_root/private-reference" \
  --wheel "$dtype_root/private-reference/pytorch-reference-wheel.whl" \
  --copied-manifest "$dtype_root/evidence/private-copy-manifest.json" \
  --source-evidence "$dtype_root/evidence/upstream-source" \
  --output "$dtype_root/evidence/dtype-properties"
~~~

The collector starts exactly one fresh private Python with `-I -B` and the
distinct physical `tests/dtype_properties_v1/reference.py` path. Site loading
is required by the copied private installation and verified. The collector
and pure reader use `-I -S -B` and never import Torch.

For each dtype, the writer reads `is_floating_point`, `is_complex`, `is_signed`
and `itemsize`, invokes `to_real()` and `to_complex()`, then reads `abbr`.
Every actual result is retained, regardless of success or exception. All 329
requested inputs must appear; no predicted return/exception count is forced.

Returned records preserve exact Python type, representation and complete value.
Dtype conversions are resolved by actual singleton identity. Exception records
retain type, unmodified message and UTF-8 bytes, representation, arguments and
their representations, instance attributes and the complete chained Python
traceback. Every captured warning is retained. Error text is not normalized.

The raw rows are authoritative. The pure reader maps only recognized actual
RuntimeErrors to the declared ABI statuses. An unrecognized actual error makes
readback fail while the entire original row remains saved.

## Actual ABI expectation encoding

`actual-packed.raw` contains little-endian `<5Q` tuples:

`(native_index, operation, dtype, index, packed_actual_result)`.

The reader derives each value solely from actual public records. An abbreviation
becomes one length request and one request per actual ASCII byte. Every
expansion entry retains the public observation index and original raw-row
SHA-256. No Undefined, count sentinel, out-of-range integer or invalid operation
is sent to Torch.

The source table predicts 221 abbreviation bytes and therefore 550 ABI tuples.
The actual reader does not force those predictions; it derives and reports the
fresh observed byte and tuple counts. Later native qualification must compare
every resulting tuple and separately exercise raw ABI boundary controls.
Source-model checks are not actual native comparisons.

## Independent pure replay

~~~sh
dtype_root="$RUNNER_TEMP/hia-dtype-properties"

python3.12 -I -S -B tests/dtype_properties_v1/collect.py \
  --prefix "$dtype_root/private-reference" \
  --wheel "$dtype_root/private-reference/pytorch-reference-wheel.whl" \
  --copied-manifest "$dtype_root/evidence/private-copy-manifest.json" \
  --source-evidence "$dtype_root/evidence/upstream-source" \
  --output "$dtype_root/evidence/dtype-properties" \
  --verify-only \
  --readback-output "$dtype_root/evidence/dtype-properties-independent-readback.json"
~~~

This path starts no child and imports no Torch. It rereads the entire owned
receipt and both streams, actual process/source/interpreter identities,
complete installation, all source captures, both maps and all 329 raw rows.
It regenerates every packed ABI byte and compares the saved collection.
Historical lock inode identity stays separate from the current restored inode;
only live collection requires them to be equal.

Pure replay requires the original absolute workspace/private/evidence paths
and matching complete mapped host-file bytes. A changed restored host library
causes failure rather than an identity substitution. This package does not
claim arbitrary cross-host relocation.

## Retain the whole evidence

Archive both complete new source directories and all pinned parents; the
original preparation workflow; the whole private prefix including its wheel;
all preparation manifests, dependency plans and reports; every fixed upstream
capture; and the entire collection directory.

The collection includes unfiltered JSONL rows, singleton bindings, process
maps, both private/source receipts, the whole observation report, original
stdout, stderr and process receipt, actual supervisor source/interpreter
copies, packed ABI bytes and complete readback. Failed collection also saves
whatever partial actual report and original process receipt exist. Interrupted
or incomplete observation never receives the complete-observation status.

No workflow dispatch, reference execution or native qualification is included
in this source-only delivery.
