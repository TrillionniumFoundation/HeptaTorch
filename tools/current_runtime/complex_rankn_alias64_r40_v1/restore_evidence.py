#!/usr/bin/env python3
"""Restore complete frozen execution records; never execute a restored program."""
import argparse, base64, hashlib, io, json, lzma, os, stat, tarfile
from pathlib import Path, PurePosixPath

def need(v, m):
    if not v: raise RuntimeError(m)
def sha(v): return hashlib.sha256(v).hexdigest()
def unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "duplicate JSON key")
        out[k] = v
    return out
def parse(raw): return json.loads(raw, object_pairs_hook=unique)
def rel(name):
    p = PurePosixPath(name)
    need(type(name) is str and name and "\\" not in name and "\x00" not in name and not p.is_absolute() and str(p) == name and all(x not in ("", ".", "..") for x in p.parts), "canonical relative member")
    return p
def clean(p):
    need(p.is_absolute() and ".." not in p.parts, "absolute canonical path")
    at = Path(p.anchor)
    for part in p.parts[1:]:
        at = at / part
        if os.path.lexists(at): need(not stat.S_ISLNK(os.lstat(at).st_mode), "no symlink")
    return p
def physical(st):
    return tuple(getattr(st, k) for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns"))
def read(p, pin):
    clean(p)
    with p.open("rb") as f:
        a = os.fstat(f.fileno())
        need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1, "single regular file")
        raw = f.read(pin.get("bytes", 512*1024*1024) + 1)
        b = os.fstat(f.fileno())
    need(physical(a) == physical(b) == physical(os.lstat(p)), "input changed")
    need(sha(raw) == pin["sha256"] and ("bytes" not in pin or len(raw) == pin["bytes"]), "complete pinned input")
    return raw
def write(p, raw):
    clean(p); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    p.chmod(0o444)
def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--inputs-sha256", required=True)
    a = ap.parse_args()
    pkg = clean(Path(__file__).absolute().parent)
    dst = clean(a.output)
    need(not dst.exists() and dst.parent.is_dir(), "absent output and existing parent")
    idx = parse(read(pkg/"EVIDENCE_INPUTS.json", {"sha256":a.inputs_sha256}))
    need(idx["schema"] == "heptatorch.complex-rankn-alias64-final.evidence-inputs.r40.v1", "schema")
    own = {n:read(pkg/rel(n), p) for n,p in idx["files"].items()}
    need("restore_evidence.py" in own, "pinned entry")
    joined = b"".join(own[n] for n in idx["archive"]["parts"])
    need(len(joined) == idx["archive"]["encoded"]["bytes"] and sha(joined) == idx["archive"]["encoded"]["sha256"], "encoded archive")
    compressed = base64.b64decode(joined, validate=True)
    need(len(compressed) == idx["archive"]["compressed"]["bytes"] and sha(compressed) == idx["archive"]["compressed"]["sha256"], "compressed archive")
    limit = idx["archive"]["decoded"]["bytes"]
    need(type(limit) is int and 0 < limit <= 512*1024*1024, "bounded archive")
    with lzma.LZMAFile(io.BytesIO(compressed)) as stream: raw = stream.read(limit+1)
    need(len(raw) == limit and sha(raw) == idx["archive"]["decoded"]["sha256"], "complete tar")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        members = archive.getmembers()
        need(len(members) == idx["member_count"] + 1 and len({m.name for m in members}) == len(members), "unique exact member count")
        manifest = archive.getmember("MANIFEST.json")
        need(manifest.isfile() and manifest.size == idx["manifest"]["bytes"] and not manifest.pax_headers, "ordinary pinned manifest")
        manifest_raw = archive.extractfile(manifest).read()
        need(sha(manifest_raw) == idx["manifest"]["sha256"], "manifest digest")
        contract = parse(manifest_raw)
        need(contract["schema"] == "heptatorch.complex-rankn-alias64-final.evidence-members.r40.v1", "manifest schema")
        pins = contract["members"]
        need("MANIFEST.json" not in pins and len(pins) == idx["member_count"], "manifest membership")
        pins["MANIFEST.json"] = idx["manifest"]
        need({m.name for m in members} == set(pins), "complete exact membership")
        for m in members:
            rel(m.name); p = pins[m.name]
            need(m.isfile() and not m.pax_headers and m.size == p["bytes"], "ordinary exact member")
            data = archive.extractfile(m).read()
            need(sha(data) == p["sha256"], "member digest")
        dst.mkdir(mode=0o700)
        for m in members: write(dst/rel(m.name), archive.extractfile(m).read())
    need(sorted(str(p.relative_to(dst)) for p in dst.rglob("*") if p.is_file()) == sorted(pins), "restored membership")
    for n,p in pins.items(): read(dst/rel(n), p)
    for n,p in idx["files"].items(): read(pkg/rel(n), p)
    report = {"schema":"heptatorch.complex-rankn-alias64-final.evidence-restore.r40.v1","status":"PASS_COMPLETE_PINNED_EVIDENCE","members":len(members),"bytes":sum(p["bytes"] for p in pins.values()),"inputs_sha256":a.inputs_sha256,"programs_executed":False}
    print(json.dumps(report, sort_keys=True), flush=True)
if __name__ == "__main__": main()
