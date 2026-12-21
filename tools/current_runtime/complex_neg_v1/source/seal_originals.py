"""Seal every selected original as a deterministic content-addressed XZ capsule."""
import argparse, base64, hashlib, io, json, lzma, os, stat, tarfile, time
from pathlib import Path

def pin(b): return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
def enc(v): return (json.dumps(v, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def physical(p):
    s = p.lstat()
    assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink == 1
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]
def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as f: f.write(b); f.flush(); os.fsync(f.fileno())

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--session", type=Path, required=True)
    ap.add_argument("--review", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args(); a.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic(); files = []; objects = {}; inputs = {}
    for label, root in [("session", a.session), ("independent-review", a.review)]:
        assert root.is_dir() and not root.is_symlink()
        for p in sorted(root.rglob("*")):
            if p.is_dir(): assert not p.is_symlink(); continue
            before = physical(p); b = p.read_bytes(); assert before == physical(p)
            identity = pin(b); name = label + "/" + p.relative_to(root).as_posix()
            files.append({"path": name, "mode": stat.S_IMODE(before[2]), **identity,
                          "original_path": str(p), "original_physical": before})
            objects.setdefault(identity["sha256"], b)
            assert objects[identity["sha256"]] == b
            inputs[str(p)] = {"physical": before, **identity}
    manifest = {"schema": "heptatorch.complex-neg.originals.v1", "files": files,
                "logical_files": len(files), "logical_bytes": sum(x["bytes"] for x in files),
                "objects": [{"sha256": k, "bytes": len(v)} for k, v in sorted(objects.items())],
                "object_count": len(objects), "historical_physical_identity_transferred": False}
    manifest_raw = enc(manifest); put(a.output / "manifest.json", manifest_raw)
    tar_hash = hashlib.sha256(); tar_size = 0
    archive = a.output / "originals.tar.xz"
    with archive.open("xb") as raw:
        with lzma.LZMAFile(raw, "w", format=lzma.FORMAT_XZ, preset=6) as compressed:
            class Sink:
                def write(self, b):
                    nonlocal tar_size
                    tar_hash.update(b); tar_size += len(b); return compressed.write(b)
            with tarfile.open(fileobj=Sink(), mode="w|", format=tarfile.USTAR_FORMAT) as tf:
                for name, b in [("manifest.json", manifest_raw), *[("objects/" + k, v) for k, v in sorted(objects.items())]]:
                    info = tarfile.TarInfo(name); info.size = len(b); info.mode = 0o600
                    info.uid = info.gid = info.mtime = 0; info.uname = info.gname = ""
                    tf.addfile(info, io.BytesIO(b))
        raw.flush(); os.fsync(raw.fileno())
    compressed = archive.read_bytes(); parts = []
    for index, offset in enumerate(range(0, len(compressed), 45000)):
        block = compressed[offset:offset + 45000]; data = base64.b64encode(block) + b"\n"
        name = "parts/" + str(index).zfill(4) + ".b64"; put(a.output / name, data)
        parts.append({"path": name, **pin(data), "decoded_offset": offset, "decoded": pin(block)})
    for name, row in inputs.items():
        p = Path(name); assert physical(p) == row["physical"] and pin(p.read_bytes()) == {k: row[k] for k in ("bytes", "sha256")}
    index = {"schema": "heptatorch.complex-neg.capsule.v1", "compression": "xz", "archive": pin(compressed),
             "tar": {"bytes": tar_size, "sha256": tar_hash.hexdigest()}, "manifest": pin(manifest_raw),
             "logical_files": len(files), "logical_bytes": manifest["logical_bytes"],
             "object_count": len(objects), "parts": parts}
    put(a.output / "index.json", enc(index))
    report = {"status": "SEALED_COMPLETE_SELECTED_ORIGINALS", "index": pin(enc(index)),
              "archive": pin(compressed), "logical_files": len(files), "logical_bytes": manifest["logical_bytes"],
              "objects": len(objects), "parts": len(parts), "all_original_files_unchanged": True,
              "elapsed_seconds": time.monotonic() - started, "new_native_execution": False, "new_Torch_execution": False}
    put(a.output / "report.json", enc(report)); print(json.dumps(report), flush=True)

if __name__ == "__main__": main()
