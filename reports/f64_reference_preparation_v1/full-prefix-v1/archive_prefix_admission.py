#!/usr/bin/env python3
"""Preserve the complete full-prefix admission reports and every added header."""
from pathlib import Path
import hashlib, json, os, stat, zipfile
BASE = Path(__file__).resolve().parent
SELECTED = BASE.parents[1] / "torch-reference-recovery/selected-reference-v2"
ANCHOR = Path("/dev/shm/heptatorch-source33-2831-c10d-v3/execution-v3/candidate/compatibility/pytorch-official-wheel-members.json")
OUTPUT = BASE / "HeptaTorch_F64_FullPrefix_PhysicalAdmission_v1.zip"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def need(value, why):
    if not value: raise ValueError(why)
paths = { "source/" + p.name: p for p in (BASE / "complete_prefix.py", Path(__file__).resolve()) }
paths.update({"proofs/" + p.name: p for p in sorted((BASE / "full-prefix").iterdir()) if p.is_file()})
paths.update({"fixed-metadata/" + p.name: p for p in sorted((BASE / "fixed-metadata").iterdir())})
paths.update({
    "original-selected/installed-selected-files.json": SELECTED / "installed-selected-files.json",
    "original-selected/materialization.json": SELECTED / "materialization.json",
    "official/whole-wheel-member-anchor.json": ANCHOR,
    "official/all-original-members.jsonl.gz": SELECTED / "official-extracted/16999585935/all-original-members.jsonl.gz",
})
headers = json.loads((BASE / "full-prefix/added-headers.json").read_bytes())
need(len(headers) == 9560, "complete newly restored header population")
for relative in headers:
    paths["added-headers/" + relative] = SELECTED / "prefix" / relative
manifest = {"schema": "heptatorch.f64-full-prefix.physical-admission-archive.v1",
            "standalone_reference_runtime": False,
            "scope": "All complete new reports, source, original member anchors, selected-prefix metadata, and 9560 added header bytes. Existing Python, Torch, NumPy, and wheel bytes remain in their unchanged original archive lineage and live prefix.",
            "files": {}}
with zipfile.ZipFile(OUTPUT, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for name, path in sorted(paths.items()):
        a = path.lstat()
        need(stat.S_ISREG(a.st_mode) and path.resolve() == path, "regular physical artifact input")
        raw = path.read_bytes()
        b = path.lstat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
        need(fields(a) == fields(b), "stable entire artifact input")
        mode = stat.S_IMODE(b.st_mode)
        digest = sha(raw)
        if name.startswith("added-headers/"):
            expected = headers[name[len("added-headers/"):]]
            need(len(raw) == expected["bytes"] and digest == expected["sha256"] and mode == expected["mode"],
                 "exact admitted restored header")
        item = zipfile.ZipInfo(name)
        item.create_system = 3
        item.external_attr = (stat.S_IFREG | mode) << 16
        item.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(item, raw)
        manifest["files"][name] = dict(bytes=len(raw), sha256=digest, mode=mode)
    raw = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    item = zipfile.ZipInfo("MANIFEST.json")
    item.create_system = 3
    item.external_attr = (stat.S_IFREG | 0o644) << 16
    item.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(item, raw)
readback = {}
with zipfile.ZipFile(OUTPUT) as z:
    need(len(z.infolist()) == len(set(z.namelist())) == len(paths) + 1, "exact complete artifact namespace")
    need(set(z.namelist()) == set(paths) | {"MANIFEST.json"}, "complete artifact roles")
    saved_manifest = z.read("MANIFEST.json")
    need(saved_manifest == raw, "whole manifest readback")
    for name, expected in manifest["files"].items():
        member = z.getinfo(name)
        observed = z.read(member)
        need(len(observed) == expected["bytes"] and sha(observed) == expected["sha256"]
             and (member.external_attr >> 16) & 0o7777 == expected["mode"], "all archive SHA CRC EOF and modes")
        readback[name] = expected
report = dict(status="PASS_COMPLETE_ADMISSION_ARCHIVE_READBACK",
              path=str(OUTPUT), bytes=OUTPUT.stat().st_size, sha256=sha(OUTPUT.read_bytes()),
              original_files=len(paths), added_header_files=len(headers),
              manifest_bytes=len(raw), manifest_sha256=sha(raw),
              standalone_reference_runtime=False, every_member_read_completely=True,
              numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
(BASE / "archive-readback.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps(report, sort_keys=True), flush=True)
