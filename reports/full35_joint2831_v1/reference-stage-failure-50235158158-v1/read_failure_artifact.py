#!/usr/bin/env python3
"""Read fixed failed-run originals without executing their source or workloads."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import traceback
import zipfile

RUN = 50235158158
ARTIFACT = 17200865572
ZIP_BYTES = 3555682195
ZIP_SHA = "d474aaeeb96413c8c4f0b83eb78ba96dfb0daa97c7ba00119ce77889d1b06815"
INNER = "complete-controller-reference-and-F64.tar.gz"
INNER_BYTES = 3076433000
INNER_SHA = "9b99699921e62a2f5cdfb74a5acad9515c432e92c711e1996a4e7e7ae5e346fb"
MANIFEST = INNER + ".manifest.jsonl.gz"
MANIFEST_BYTES = 2526447
MANIFEST_SHA = "f149d1e2eb02eb9d89a3aa844b28e99db55382c18ab2c2d659e83a14b444a5fb"
ENTRIES = 54524
FILES = 49922
RAW_BYTES = 5322021050
EXACT = {"report.json", "original-F64/report.json", "original-F64-argv.json"}
PREFIXES = (
    "original-F64/strict-two-control-reference/",
    "original-F64/strict-two-controls/",
    "stages/06-original-F64-under-fixed-V5-ancestor/",
    "complete-full35-inputs/candidate/tests/f64_half_controls/",
)


def need(ok, message):
    if not ok:
        raise ValueError("fixed failed-run artifact: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, raw):
    need(not path.exists() and not path.is_symlink(), "fresh output " + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o644)


def safe(name, dot=False):
    p = PurePosixPath(name)
    return ((dot and name == ".") or (name and str(p) == name and not p.is_absolute()
            and all(part not in ("", ".", "..") for part in p.parts)))


def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and path.resolve(strict=True) == path,
         "canonical single-link original ZIP")
    return [s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink]


class Counted:
    def __init__(self, stream):
        self.stream, self.count, self.digest = stream, 0, hashlib.sha256()

    def read(self, size=-1):
        raw = self.stream.read(size)
        self.count += len(raw)
        self.digest.update(raw)
        return raw

    def tell(self):
        return self.count


def read_all(stream):
    digest, total = hashlib.sha256(), 0
    while True:
        raw = stream.read(1024 * 1024)
        if not raw:
            break
        total += len(raw)
        digest.update(raw)
    return {"bytes": total, "sha256": digest.hexdigest()}


def selected(name):
    return name in EXACT or any(name.startswith(prefix) for prefix in PREFIXES)


def read_inner(z, info, manifest, output):
    observed, chosen, file_count, raw_count = {}, {}, 0, 0
    with z.open(info) as raw:
        counted = Counted(raw)
        with gzip.GzipFile(fileobj=counted, mode="rb") as gz:
            with tarfile.open(fileobj=gz, mode="r|") as archive:
                for member in archive:
                    name = member.name
                    need(safe(name, True) and name not in observed and name in manifest,
                         "one exact manifest member " + name)
                    row = {"mode": member.mode}
                    if member.isfile():
                        file_count += 1
                        raw_count += member.size
                        row.update(type="file", bytes=member.size)
                        need(type(member.size) is int and member.size >= 0, "nonnegative regular size")
                        capture = selected(name)
                        target = output / "selected" / name
                        if capture:
                            need(member.size <= 128 * 1024 * 1024, "bounded diagnostic file " + name)
                            need(not target.exists() and not target.is_symlink(), "fresh selected path")
                            target.parent.mkdir(parents=True, exist_ok=True)
                        destination = target.open("xb") if capture else None
                        digest, n = hashlib.sha256(), 0
                        try:
                            with archive.extractfile(member) as stream:
                                while True:
                                    data = stream.read(1024 * 1024)
                                    if not data:
                                        break
                                    digest.update(data)
                                    n += len(data)
                                    if destination is not None:
                                        destination.write(data)
                            need(n == member.size, "complete TAR member EOF")
                        finally:
                            if destination is not None:
                                destination.flush()
                                os.fsync(destination.fileno())
                                destination.close()
                        row["sha256"] = digest.hexdigest()
                        if capture:
                            target.chmod(member.mode)
                            chosen[name] = dict(row)
                    elif member.isdir():
                        row["type"] = "directory"
                    elif member.issym():
                        row.update(type="symlink", target=member.linkname)
                        need(not PurePosixPath(member.linkname).is_absolute(), "relative original symlink")
                        parts = list(PurePosixPath(name).parent.parts)
                        for part in PurePosixPath(member.linkname).parts:
                            if part == "..":
                                need(bool(parts), "confined original symlink")
                                parts.pop()
                            elif part not in ("", "."):
                                parts.append(part)
                        need(not selected(name), "selected diagnostic source is a regular file")
                    else:
                        raise ValueError("unexpected original member type: " + name)
                    need(row == manifest[name], "full original bytes/mode/type " + name)
                    observed[name] = row
            # Consume the actual gzip footer even if TAR iteration stopped at end blocks.
            while gz.read(1024 * 1024):
                pass
        need(counted.read(1) == b"", "complete inner ZIP member EOF")
        need(counted.count == INNER_BYTES and counted.digest.hexdigest() == INNER_SHA,
             "complete inner compressed bytes and original SHA")
    need(observed == manifest and len(observed) == ENTRIES and file_count == FILES
         and raw_count == RAW_BYTES, "entire original manifest population")
    need(EXACT <= chosen.keys(), "all fixed root/F64 reports present")
    need(any(p.startswith(PREFIXES[0]) and p.endswith("stderr") for p in chosen),
         "the original strict-control supervisor stderr was selected")
    for name, row in chosen.items():
        path = output / "selected" / name
        with path.open("rb") as stream:
            actual = read_all(stream)
        need(actual == {"bytes": row["bytes"], "sha256": row["sha256"]}
             and stat.S_IMODE(path.stat().st_mode) == row["mode"], "fresh complete selected readback")
    return {"entries": len(observed), "files": file_count, "raw_bytes": raw_count,
            "all_original_members_bytes_modes_types_equal": True, "gzip_crc_and_EOF": True,
            "selected": chosen}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    archive = args.archive.absolute()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    before = identity(archive)
    report = {"schema": "heptatorch.fixed-failed-joint-artifact-readback.v1",
              "original_run_id": RUN, "original_artifact_id": ARTIFACT,
              "new_native_or_Torch_executed": False, "numerical_qualification_added": False}
    try:
        with archive.open("rb") as stream:
            original = read_all(stream)
        need(original == {"bytes": ZIP_BYTES, "sha256": ZIP_SHA}, "complete original artifact ZIP SHA")
        zip_rows = {}
        with zipfile.ZipFile(archive) as z:
            infos = z.infolist()
            need(len({i.filename for i in infos}) == len(infos), "unique ZIP member names")
            need(all(safe(i.filename.rstrip("/")) for i in infos), "safe ZIP member names")
            inner = [i for i in infos if i.filename == INNER]
            manifests = [i for i in infos if i.filename == MANIFEST]
            need(len(inner) == len(manifests) == 1, "exact fixed root archive and manifest")
            raw_manifest = z.read(manifests[0])
            need(len(raw_manifest) == MANIFEST_BYTES and sha(raw_manifest) == MANIFEST_SHA,
                 "whole original compressed manifest")
            rows = [json.loads(line) for line in gzip.decompress(raw_manifest).splitlines()]
            need(len(rows) == ENTRIES and len({r["path"] for r in rows}) == len(rows),
                 "complete unique original manifest")
            manifest = {r["path"]: {k: v for k, v in r.items() if k != "path"} for r in rows}
            save(output / MANIFEST, raw_manifest)
            report["inner"] = read_inner(z, inner[0], manifest, output)
            for info in infos:
                if info.filename == INNER:
                    row = {"bytes": INNER_BYTES, "sha256": INNER_SHA}
                elif info.filename == MANIFEST:
                    row = {"bytes": MANIFEST_BYTES, "sha256": MANIFEST_SHA}
                else:
                    with z.open(info) as stream:
                        row = read_all(stream)
                need(row["bytes"] == info.file_size, "whole ZIP member EOF/CRC")
                zip_rows[info.filename] = dict(row, crc32=info.CRC)
        need(identity(archive) == before, "original complete ZIP physical identity unchanged")
        report.update(status="PASS_COMPLETE_FIXED_FAILED_RUN_ARCHIVE_AND_SELECTED_DIAGNOSTICS",
                      artifact=original, zip_members=zip_rows, original_zip_retained=True,
                      original_zip_unchanged=True)
    except BaseException:
        report.update(status="FAIL_FIXED_FAILED_RUN_ARTIFACT_READBACK", error=traceback.format_exc())
        raise
    finally:
        save(output / "readback.json", (json.dumps(report, indent=2, sort_keys=True) + "\n").encode())
        print(json.dumps({"status": report["status"], "run_id": RUN,
                          "new_native_or_Torch_executed": False}), flush=True)


if __name__ == "__main__":
    main()
