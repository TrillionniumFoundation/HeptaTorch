#!/usr/bin/env python3
"""Synthetic archive-reader checks; this does not read or qualify the failed run."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile
import types
import zipfile

ROOT = Path(__file__).resolve().parent
RAW = (ROOT / "read_failure_artifact.py").read_bytes()
M = types.ModuleType("fixed_failure_reader_controls")
M.__file__ = str(ROOT / "read_failure_artifact.py")
exec(compile(RAW, M.__file__, "exec", dont_inherit=True, optimize=0), M.__dict__)
OUT = ROOT / "reader-controls-v1"
OUT.mkdir()
FILES = {"report.json": b"{\"synthetic\":true}\n", "original-F64/report.json": b"{}\n",
         "original-F64-argv.json": b"[]\n",
         "original-F64/strict-two-control-reference/runner.stderr": b"synthetic failure\n"}
ROWS = {name: dict(type="file", mode=0o640, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        for name, raw in FILES.items()}
B = io.BytesIO()
with tarfile.open(fileobj=B, mode="w") as archive:
    for name, raw in FILES.items():
        member = tarfile.TarInfo(name)
        member.mode, member.size = 0o640, len(raw)
        archive.addfile(member, io.BytesIO(raw))
COMPRESSED = gzip.compress(B.getvalue())
M.INNER_BYTES = len(COMPRESSED)
M.INNER_SHA = hashlib.sha256(COMPRESSED).hexdigest()
M.ENTRIES = M.FILES = len(FILES)
M.RAW_BYTES = sum(map(len, FILES.values()))
ZIP = OUT / "synthetic.zip"
with zipfile.ZipFile(ZIP, "w") as archive:
    archive.writestr(M.INNER, COMPRESSED)


def run(name, rows):
    target = OUT / name
    target.mkdir()
    with zipfile.ZipFile(ZIP) as archive:
        return M.read_inner(archive, archive.getinfo(M.INNER), rows, target)


positive = run("positive", ROWS)
assert positive["files"] == 4 and len(positive["selected"]) == 4
rejects = []
for name, modify in [
    ("full-member-content", lambda rows: rows["report.json"].update(sha256="0" * 64)),
    ("full-member-mode", lambda rows: rows["report.json"].update(mode=0o644)),
    ("missing-manifest-member", lambda rows: rows.pop("report.json")),
]:
    changed = json.loads(json.dumps(ROWS))
    modify(changed)
    try:
        run(name, changed)
    except ValueError as error:
        rejects.append(dict(name=name, error=str(error)))
    else:
        raise AssertionError(name + " was accepted")
M.INNER_SHA = "0" * 64
try:
    run("complete-inner-sha", ROWS)
except ValueError as error:
    rejects.append(dict(name="complete-inner-sha", error=str(error)))
else:
    raise AssertionError("wrong full inner SHA was accepted")
report = dict(status="PASS_SYNTHETIC_READER_CONTROLS_ONLY", positives=1, rejections=rejects,
              reader_sha256=hashlib.sha256(RAW).hexdigest(), original_artifact_read=False,
              numerical_qualification_added=False, HIA_or_Torch_executed=False)
(OUT / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps(dict(status=report["status"], positives=1, rejections=len(rejects))))
