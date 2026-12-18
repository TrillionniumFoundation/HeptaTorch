#!/usr/bin/env python3
"""Read complete immutable source packages; never import their code."""
import ast
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import tarfile

ROOT = Path(__file__).resolve().parent
EXPECT = {
    "f64": dict(manifest=(21105, "29c36cfe0b0b2861419457e69918d7e1382ecce96a7d46a1a7ac1c841fbc2edc"),
                archive=(488232, "10029f4ee37980f435f562795c5a7e7a51e10762248f1780a460c76c9741135d"), count=110, total=7735468),
    "half": dict(manifest=(28252, "6a0b3541412976672e7b4abeddc714aa198139f9ec705fcaa769748e7e72f9a0"),
                 archive=(471936, "875d8dc72d0e8c7d15b3aa0f9c90176cbe4c90a532895d5a85d73395e4a87c0b"), count=146, total=11400278),
}
def need(ok, why):
    if not ok:
        raise ValueError(why)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def exact(raw, pair):
    need((len(raw), hashlib.sha256(raw).hexdigest()) == pair, "complete immutable input")
def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
reports = {}
for family, expect in EXPECT.items():
    manifest_raw = (ROOT / (family + "-source-manifest.json")).read_bytes()
    exact(manifest_raw, expect["manifest"])
    manifest = json.loads(manifest_raw)
    text = (ROOT / (family + "-source.tar.xz.b64")).read_text()
    archive = base64.b64decode("".join(text.split()), validate=True)
    exact(archive, expect["archive"])
    dec = lzma.LZMADecompressor()
    raw = dec.decompress(archive, max_length=16 * 1024 * 1024)
    need(dec.eof and not dec.unused_data, "one complete XZ stream, bounded EOF")
    need(manifest["file_count"] == len(manifest["files"]) == expect["count"], "full source file census")
    need(manifest["payload_bytes"] == expect["total"], "whole payload identity")
    observed = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as tf:
        for member in tf.getmembers():
            name = PurePosixPath(member.name)
            need(not name.is_absolute() and ".." not in name.parts and str(name) == member.name, "relative canonical tar name")
            need(member.isfile() and not member.issym() and not member.islnk(), "regular original member")
            need(member.name not in observed and member.name in manifest["files"], "one known member")
            payload = tf.extractfile(member).read()
            row = pin(payload)
            row["mode"] = member.mode
            need(row == manifest["files"][member.name], "whole original member bytes/mode: " + member.name)
            observed[member.name] = row
            if member.name in ("bridge.py", "current48.py"):
                target = ROOT / (family + "-" + member.name)
                need(not target.exists(), "fresh independent source copy")
                target.write_bytes(payload)
    need(set(observed) == set(manifest["files"]), "no omitted source member")
    need(sum(v["bytes"] for v in observed.values()) == expect["total"], "all payload bytes checked")
    source = (ROOT / (family + "-bridge.py")).read_bytes()
    tree = ast.parse(source)
    constants = {}
    for item in tree.body:
        if isinstance(item, ast.Assign) and len(item.targets) == 1 and isinstance(item.targets[0], ast.Name):
            try:
                constants[item.targets[0].id] = ast.literal_eval(item.value)
            except (ValueError, TypeError, SyntaxError):
                pass
    reports[family] = dict(manifest=pin(manifest_raw), archive=pin(archive), tar=pin(raw),
        members=observed, bridge=pin(source), literal_constants=constants,
        every_member_bytes_and_mode_verified=True, source_code_imported_or_executed=False)
result = dict(schema="heptatorch.original-f64-half-source-package-independent-read.r155.v1",
    status="PASS_COMPLETE_ORIGINAL_SOURCE_ARCHIVE_READBACK", packages=reports,
    native_executed=False, Torch_executed=False, qualification_transferred=False)
(ROOT / "original-source-packages-readback.json").write_bytes(encode(result))
print(json.dumps(dict(status=result["status"], packages={k: dict(files=len(v["members"]),
    bridge=v["bridge"], builder=v["literal_constants"].get("BUILDER")) for k,v in reports.items()}), sort_keys=True))
