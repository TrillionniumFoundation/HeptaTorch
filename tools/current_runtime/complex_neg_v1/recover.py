"""Restore every pinned original without executing archived programs."""
import argparse, base64, hashlib, io, json, lzma, os, stat, tarfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
def pin(b): return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
def enc(v): return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def identity(p):
    s = p.lstat(); assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink == 1
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
def put(p, b, mode=0o644):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())
    p.chmod(mode)

def recover(archive_root, output):
    output.mkdir(parents=True, exist_ok=False); inputs = {}
    def read(p):
        before = identity(p); b = p.read_bytes(); assert before == identity(p)
        inputs[str(p)] = {"physical": before, **pin(b)}; return b
    index = json.loads(read(archive_root / "index.json"))
    assert index["schema"] == "heptatorch.complex-neg.capsule.v1" and index["compression"] == "xz"
    parts = []; offset = 0
    for row in index["parts"]:
        name = PurePosixPath(row["path"])
        assert name.parts[0] == "parts" and len(name.parts) == 2 and name.suffix == ".b64"
        raw = read(archive_root / name)
        assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
        b = base64.b64decode(raw, validate=False)
        assert base64.b64encode(b) + b"\n" == raw and pin(b) == row["decoded"]
        assert row["decoded_offset"] == offset; offset += len(b); parts.append(b)
    compressed = b"".join(parts); assert pin(compressed) == index["archive"]
    tar = lzma.decompress(compressed); assert pin(tar) == index["tar"]
    objects = {}; restored = []
    with tarfile.open(fileobj=io.BytesIO(tar), mode="r:") as tf:
        iterator = iter(tf); first = next(iterator)
        assert first.name == "manifest.json" and first.isreg() and first.mode == 0o600
        manifest_raw = tf.extractfile(first).read(); assert pin(manifest_raw) == index["manifest"]
        manifest = json.loads(manifest_raw)
        assert manifest["schema"] == "heptatorch.complex-neg.originals.v1"
        expected = {r["sha256"]: r for r in manifest["objects"]}
        assert len(expected) == len(manifest["objects"]) == index["object_count"] == manifest["object_count"]
        for member in iterator:
            assert member.isreg() and member.mode == 0o600 and member.name.startswith("objects/")
            name = member.name[8:]; assert name in expected and name not in objects
            data = tf.extractfile(member).read(); assert pin(data) == expected[name]
            p = output / "objects" / name; put(p, data, 0o600); objects[name] = p
        assert set(objects) == set(expected)
    rows = manifest["files"]; assert len(rows) == index["logical_files"] == manifest["logical_files"]
    assert len({r["path"] for r in rows}) == len(rows)
    for row in rows:
        name = PurePosixPath(row["path"])
        assert not name.is_absolute() and name.as_posix() == row["path"]
        assert name.parts[0] in ("session", "independent-review") and all(x not in ("", ".", "..") for x in name.parts)
        assert row["mode"] & ~0o777 == 0
        data = objects[row["sha256"]].read_bytes()
        assert pin(data) == {k: row[k] for k in ("bytes", "sha256")}
        p = output / "originals" / name; put(p, data, row["mode"])
        assert pin(p.read_bytes()) == pin(data)
        restored.append({"path": row["path"], **pin(data), "mode": row["mode"], "new_physical": identity(p)})
    assert sum(r["bytes"] for r in restored) == index["logical_bytes"] == manifest["logical_bytes"]
    for name, row in inputs.items():
        p = Path(name); assert identity(p) == row["physical"] and pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    report = {"status": "PASS_COMPLETE_ORIGINALS_RESTORED", "logical_files": len(restored),
              "logical_bytes": index["logical_bytes"], "objects": len(objects), "archive": index["archive"],
              "tar": index["tar"], "manifest": index["manifest"], "inputs": inputs,
              "all_inputs_unchanged": True, "restored": restored,
              "historical_physical_identity_transferred": False, "native_executed": False, "Torch_executed": False}
    put(output / "manifest.json", manifest_raw); put(output / "report.json", enc(report))
    return {k: v for k, v in report.items() if k not in ("inputs", "restored")}

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args(); print(json.dumps(recover(HERE / "archive", a.output.resolve())), flush=True)

if __name__ == "__main__": main()
