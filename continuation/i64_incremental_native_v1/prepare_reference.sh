#!/usr/bin/env bash
# Preserve the two complete original fixed-wheel preparation bodies with explicit roots.
set -euo pipefail
test "$#" -eq 2
repository="$1"
reference_root="$2"
test "$PWD" = "$repository"
test ! -e "$reference_root"
set -euo pipefail
test ! -e "$reference_root"
evidence_root="$reference_root/evidence"
mkdir -p "$evidence_root"
python3.12 -m venv --copies "$reference_root/reference"
oracle_python="$reference_root/reference/bin/python"
oracle_url="$(python3.12 -I -S -B -c 'import json; w=json.load(open("compatibility/pytorch-oracle-lock.json"))["oracle"]["wheel"]; print(w["url"]+"#sha256="+w["sha256"])')"
oracle_filename="$(python3.12 -I -S -B -c 'import json; print(json.load(open("compatibility/pytorch-oracle-lock.json"))["oracle"]["wheel"]["filename"])')"
"$oracle_python" -I -B -m pip download --disable-pip-version-check --no-cache-dir \
  --no-deps --require-hashes --dest "$reference_root/wheels" "$oracle_url"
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
  --prefix "$reference_root/reference" \
  --output "$evidence_root/reference-import-before.json"
"$oracle_python" -I -B tests/layout_extensions_v1/oracle.py \
  --wheel "$reference_root/wheels/$oracle_filename" \
  --install-report "$evidence_root/pytorch-install.json" \
  --output "$evidence_root/oracle-before.json"

root="$reference_root"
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
set -euo pipefail
sha256sum --check <<'PINS'
fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e  tests/pinned_reference_custody.py
ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae  tests/pytorch_oracle.py
a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599  tools/private_reference_single_link_v1/prepare.py
d9d4c17f6f321f266cc1110bc65b1b21d62af06d7f5eaf9c56c3703ba6b9fde9  tests/private_reference_single_link_v1/source_controls.py
PINS
test ! -e build
mkdir -m 700 build
test ! -e build/pytorch-reference-wheel.whl
test ! -e build/pytorch-reference-installed
python3.12 -I -S -B - "$reference_root" <<'PY'
import hashlib, json, os, pathlib, sys, traceback
root = pathlib.Path.cwd()
source = pathlib.Path(sys.argv[1])/"evidence/pytorch-install.json"
output = pathlib.Path(sys.argv[1])/"evidence/original-role-copies.json"
def stable(info):
    return tuple(getattr(info,key) for key in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"))
report = dict(schema="heptatorch.unified4005.original-reference-role-copies.v1",status="ENTERED_ONCE",
    source=str(source),copies=[],actual_native=False,actual_Torch=False)
try:
    before = source.stat()
    raw = source.read_bytes()
    assert stable(source.stat()) == stable(before) and len(raw) == before.st_size and not source.is_symlink()
    installation = json.loads(raw)
    for name in ("torch","numpy"):
        rows = [r for r in installation["install"] if r.get("metadata",{}).get("name","").lower() == name]
        assert len(rows) == 1 and rows[0]["requested"] is True
    digest = dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    report["complete_original_identity"] = digest
    for name in ("pytorch-install.json","pytorch-reference-support-install.json"):
        destination = root/"build"/name
        assert not destination.exists() and not destination.is_symlink()
        with destination.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        assert destination.read_bytes() == raw
        report["copies"].append(dict(path=str(destination),identity=digest,whole_original_bytes_unchanged=True))
    assert stable(source.stat()) == stable(before) and source.read_bytes() == raw
    report["status"] = "PASS_ORIGINAL_SAME_EXECUTION_PIP_BYTES_IN_BOTH_DECLARED_ROLES"
except BaseException:
    report["status"] = "FAIL"
    report["complete_failure"] = traceback.format_exc()
    raise
finally:
    output.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n",encoding="utf-8")
PY
python3.12 -I -S -B tests/private_reference_single_link_v1/source_controls.py \
  --output "$reference_root/source-controls.json"
"$reference_root/private-reference/bin/python3.12" -I -B \
  tools/private_reference_single_link_v1/prepare.py \
  --repository "$repository" \
  --prefix "$reference_root/private-reference" \
  --wheel "$reference_root/private-reference/pytorch-reference-wheel.whl" \
  --copied-manifest "$reference_root/evidence/private-copy-manifest.json" \
  --output "$reference_root/independent-preparation" \
  2>&1 | tee "$reference_root/independent-preparation.console"
