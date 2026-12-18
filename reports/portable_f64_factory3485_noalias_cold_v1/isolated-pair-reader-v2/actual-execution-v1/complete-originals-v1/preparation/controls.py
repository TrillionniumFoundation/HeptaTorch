"""Small deterministic custody controls; no original633f execution is run."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import struct
import warnings
import zipfile

HERE = Path(__file__).resolve().parent
OUT = HERE / "archive-controls-v1"
OUT.mkdir()
spec = importlib.util.spec_from_file_location("archive633f_candidate", HERE / "preserve.py")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
source = OUT / "original"
source.mkdir()
(source / "empty-dir").mkdir()
(source / "empty").write_bytes(b"")
(source / "program.py").write_bytes(b"print('source bytes only')\n")
(source / "program.py").chmod(0o755)
(source / "\u5b8c\u6574.bin").write_bytes(bytes(range(256)) * 4096 + b"end")
dirs, files = M.tree(source, "execution")
manifest = {"control_only": True, "directories": dirs, "files": files}
good = OUT / "good.zip"
raw_manifest = M.write_zip(good, dirs, files, manifest)
observed = M.verify_zip(good, dirs, files, raw_manifest)
rows = [{"name": "complete-cross-block-empty-mode-unicode", "accepted": True, "members": len(observed)}]
good2 = OUT / "second-good.zip"
M.write_zip(good2, dirs, files, manifest)
assert M.verify_zip(good2, dirs, files, raw_manifest) == observed
rows.append({"name": "second-complete-independent-archive", "accepted": True, "members": len(observed)})

def reject(name, function):
    try:
        function()
    except Exception as error:
        rows.append({"name": name, "accepted": False, "exception": type(error).__name__, "message": str(error)})
    else:
        raise AssertionError("accepted control corruption: " + name)

def altered(name, transform):
    target = OUT / (name + ".zip")
    with zipfile.ZipFile(good) as original, zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED) as dest:
        members = [(copy.copy(i), original.read(i)) for i in original.infolist()]
        members = transform(members)
        with warnings.catch_warnings(record=True) as notes:
            warnings.simplefilter("always")
            for item, data in members:
                dest.writestr(item, data)
    return target

names = list(files)
victim = names[1]
reject("missing-member", lambda: M.verify_zip(altered("missing", lambda m: [(i, b) for i, b in m if i.filename != victim]), dirs, files, raw_manifest))
def add_extra(m):
    i = zipfile.ZipInfo("unexpected");i.create_system = 3;i.external_attr = (stat.S_IFREG | 0o644) << 16
    return m + [(i, b"extra")]
reject("extra-member", lambda: M.verify_zip(altered("extra", add_extra), dirs, files, raw_manifest))
reject("duplicate-member", lambda: M.verify_zip(altered("duplicate", lambda m: m + [m[-1]]), dirs, files, raw_manifest))
def mode(m):
    for i, b in m:
        if i.filename == victim:
            i.external_attr ^= 1 << 16
    return m
reject("wrong-mode", lambda: M.verify_zip(altered("mode", mode), dirs, files, raw_manifest))
def linked(m):
    for i, b in m:
        if i.filename == victim:
            i.external_attr = (stat.S_IFLNK | 0o777) << 16
    return m
reject("linked-member", lambda: M.verify_zip(altered("linked", linked), dirs, files, raw_manifest))
raw = good.read_bytes()
truncated = OUT / "truncated.zip";truncated.write_bytes(raw[:-1])
reject("truncated-eof", lambda: M.verify_zip(truncated, dirs, files, raw_manifest))
trailing = OUT / "trailing.zip";trailing.write_bytes(raw + b"x")
reject("trailing-eof", lambda: M.verify_zip(trailing, dirs, files, raw_manifest))
with zipfile.ZipFile(good) as z:
    chosen = next(i for i in z.infolist() if i.filename in files and i.compress_size > 10)
    at = chosen.header_offset
    name_len, extra_len = struct.unpack_from("<HH", raw, at + 26)
    data_start = at + 30 + name_len + extra_len
broken = bytearray(raw);broken[data_start] ^= 0x80
corrupt = OUT / "corrupt-compressed.zip";corrupt.write_bytes(broken)
reject("damaged-compressed-data", lambda: M.verify_zip(corrupt, dirs, files, raw_manifest))
central = bytearray(raw);at = central.find(b"PK\x01\x02")
assert at >= 0
central[at + 16] ^= 1
crcfile = OUT / "wrong-central-crc.zip";crcfile.write_bytes(central)
reject("wrong-crc", lambda: M.verify_zip(crcfile, dirs, files, raw_manifest))
link = OUT / "link";link.symlink_to(source / "program.py")
reject("source-symlink", lambda: M.inspect_file(link))
a = OUT / "hardlink-a";a.write_bytes(b"a")
b = OUT / "hardlink-b";os.link(a, b)
reject("source-hardlink", lambda: M.inspect_file(a))
p = source / "program.py";rawp = p.read_bytes();p.write_bytes(bytes([rawp[0] ^ 1]) + rawp[1:])
reject("original-changed-after-census", lambda: M.verify_zip(good, dirs, files, raw_manifest))
assert len(rows) == 14 and sum(x["accepted"] for x in rows) == 2
program = (HERE / "preserve.py").read_bytes()
report = {
    "schema": "heptatorch.existing633f.archive-controls.v1",
    "status": "PASS_SMALL_ARCHIVE_CONTROLS_ONLY",
    "positive": 2, "negative": 12, "rows": rows,
    "program": {"bytes": len(program), "sha256": hashlib.sha256(program).hexdigest()},
    "original633f_read_or_executed": False, "binding_HIA_compiler_Torch_executed": False,
}
encoded = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
(OUT / "report.json").write_bytes(encoded)
assert (OUT / "report.json").read_bytes() == encoded
print(json.dumps({"status": report["status"], "positive": 2, "negative": 12, "report_bytes": len(encoded), "sha256": hashlib.sha256(encoded).hexdigest()}), flush=True)
