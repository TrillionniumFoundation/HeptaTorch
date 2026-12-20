"""Seal all completed local proof originals into a streaming gzip archive."""
from pathlib import Path
import base64
import hashlib
import io
import json
import os
import stat
import tarfile
import gzip

ROOT = Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/to-command-clone-domain-v1")
PUBLIC = ROOT / "publication" / "repository" / "tools/current_runtime/successor_admission/to_command_clone_v1"


def h(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def info(path):
    before = path.stat()
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        assert physical(os.fstat(stream.fileno())) == physical(before)
        while True:
            chunk = stream.read(1 << 20)
            if not chunk:
                break
            size += len(chunk)
            digest.update(chunk)
        assert physical(os.fstat(stream.fileno())) == physical(before)
    assert physical(path.stat()) == physical(before) and size == before.st_size
    return dict(bytes=size, sha256=digest.hexdigest(),
                mode=stat.S_IMODE(before.st_mode), physical=physical(before))


def write_json(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return raw


def main():
    PUBLIC.mkdir(parents=True, exist_ok=False)
    rows = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if "publication" == rel.parts[0]:
            continue
        assert not path.is_symlink(), str(path)
        if path.is_file():
            rows.append(dict(path="work/" + rel.as_posix(), **info(path)))
    assert rows and len({r["path"] for r in rows}) == len(rows)
    index = dict(schema="heptatorch.to-command-clone.complete-originals.v1",
                 members=len(rows), logical_bytes=sum(r["bytes"] for r in rows), files=rows)
    index_raw = write_json(PUBLIC / "originals-manifest.json", index)
    archive = ROOT / "publication" / "originals.tar.gz"
    raw_hash = hashlib.sha256()
    raw_bytes = 0
    class RawHashWriter:
        def __init__(self, target):
            self.target = target
        def write(self, data):
            nonlocal raw_bytes
            raw_hash.update(data)
            raw_bytes += len(data)
            return self.target.write(data)
        def flush(self):
            self.target.flush()
    with archive.open("xb") as output:
        with gzip.GzipFile(filename="", fileobj=output, mode="wb", compresslevel=6, mtime=0) as zipped:
            with tarfile.open(fileobj=RawHashWriter(zipped), mode="w|", format=tarfile.USTAR_FORMAT) as tar:
                member = tarfile.TarInfo("originals-manifest.json")
                member.size = len(index_raw)
                member.mode = 0o644
                tar.addfile(member, io.BytesIO(index_raw))
                for row in rows:
                    path = ROOT / Path(row["path"]).relative_to("work")
                    assert physical(path.stat()) == row["physical"]
                    member = tarfile.TarInfo("originals/" + row["path"])
                    member.size = row["bytes"]
                    member.mode = row["mode"]
                    with path.open("rb") as stream:
                        tar.addfile(member, stream)
                    assert physical(path.stat()) == row["physical"]
        output.flush()
        os.fsync(output.fileno())
    compressed = info(archive)
    payload = PUBLIC / "payload"
    payload.mkdir()
    parts = []
    with archive.open("rb") as stream:
        while True:
            chunk = stream.read(48000)
            if not chunk:
                break
            encoded = base64.b64encode(chunk) + b"\n"
            name = "payload/part-%05d.b64" % len(parts)
            with (PUBLIC / name).open("xb") as out:
                out.write(encoded)
            parts.append(dict(path=name, bytes=len(chunk), sha256=h(chunk),
                              encoded_bytes=len(encoded), encoded_sha256=h(encoded)))
    for row in rows:
        assert info(ROOT / Path(row["path"]).relative_to("work")) == {k: row[k] for k in ("bytes", "sha256", "mode", "physical")}
    report = json.loads((ROOT / "actual-v1" / "report.json").read_text())
    assert report["status"] == "PASS_LOCAL_ORIGINAL_DTYPE_TO_COMMAND"
    assert report["all_input_bytes_modes_and_physical_identities_unchanged"]
    container = dict(schema="heptatorch.to-command-clone.container.v1",
                     compression="gzip-single-stream", members=len(rows),
                     logical_bytes=index["logical_bytes"], compressed_bytes=compressed["bytes"],
                     compressed_sha256=compressed["sha256"], tar_bytes=raw_bytes,
                     tar_sha256=raw_hash.hexdigest(), manifest_bytes=len(index_raw),
                     manifest_sha256=h(index_raw), parts=parts,
                     actual_source_sha256=report["proof"]["source_sha256"],
                     actual_routes=192, selector_cases=10, negative_controls=8,
                     native_executed=False, source33_admitted=False,
                     original35_qualified=False, default_promoted=False)
    write_json(PUBLIC / "container.json", container)
    for name in ("verify.py", "README.md"):
        raw = (ROOT / "publication" / "sources" / name).read_bytes()
        with (PUBLIC / name).open("xb") as out:
            out.write(raw)
    for name in ("to_command_clone.py", "run.py"):
        with (PUBLIC / name).open("xb") as out:
            out.write((ROOT / name).read_bytes())
    with (PUBLIC / "pack.py").open("xb") as out:
        out.write(Path(__file__).read_bytes())
    public = []
    for path in sorted(PUBLIC.rglob("*")):
        if path.is_file():
            raw = path.read_bytes()
            public.append(dict(path=path.relative_to(ROOT / "publication" / "repository").as_posix(),
                               source=str(path), bytes=len(raw), sha256=h(raw), mode="100644",
                               git_blob=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()))
    write_json(ROOT / "publication" / "prepared-rows.json", public)
    write_json(ROOT / "publication" / "seal-result.json",
               dict(status="PASS_COMPLETE_SEAL", members=len(rows), logical_bytes=index["logical_bytes"],
                    compressed_bytes=compressed["bytes"], compressed_sha256=compressed["sha256"],
                    public_files=len(public), parts=len(parts), all_originals_unchanged=True))
    print(json.dumps(dict(status="PASS_COMPLETE_SEAL", members=len(rows),
                          logical_bytes=index["logical_bytes"], compressed_bytes=compressed["bytes"],
                          compressed_sha256=compressed["sha256"], parts=len(parts),
                          public_files=len(public)), sort_keys=True))


if __name__ == "__main__":
    main()
