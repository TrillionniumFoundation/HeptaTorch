#!/usr/bin/env python3
"""Package exact regular records for restore_retained_records.py, without executing them."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    spec_raw = args.spec.read_bytes()
    spec = json.loads(spec_raw)
    output = args.output.resolve()
    need(not output.exists(), "fresh output directory")
    roots = []
    for entry in spec["roots"]:
        source = Path(entry["source"])
        need(source.exists() and not source.is_symlink(), "regular original root")
        source = source.resolve()
        need(source != output and source not in output.parents, "archive output must not be inside original root")
        prefix = PurePosixPath(entry["prefix"])
        need(not prefix.is_absolute() and prefix.parts and ".." not in prefix.parts
             and str(prefix) == entry["prefix"] and "\\" not in str(prefix), "normalized member prefix")
        roots.append((source, prefix))
    output.mkdir(parents=True)
    archive, files = output / "records.tar.xz", {}
    with lzma.open(archive, "xb", preset=3) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as bundle:
            for source, prefix in roots:
                paths = sorted(source.rglob("*")) if source.is_dir() else [source]
                for path in paths:
                    before = path.lstat()
                    need(not stat.S_ISLNK(before.st_mode), "no symbolic-link originals")
                    if stat.S_ISDIR(before.st_mode):
                        continue
                    need(stat.S_ISREG(before.st_mode), "regular complete original")
                    name = str(prefix / path.relative_to(source).as_posix()) if source.is_dir() else str(prefix)
                    need(name not in files, "unique member " + name)
                    raw = path.read_bytes()
                    after = path.lstat()
                    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
                    need(all(getattr(before, key) == getattr(after, key) for key in fields)
                         and len(raw) == before.st_size, "stable complete original " + name)
                    mode = stat.S_IMODE(before.st_mode)
                    need(mode in (0o444, 0o500, 0o600, 0o644, 0o700, 0o755), "ordinary retained mode")
                    header = tarfile.TarInfo(name)
                    header.size, header.mode, header.mtime = len(raw), mode, 0
                    bundle.addfile(header, io.BytesIO(raw))
                    files[name] = dict(bytes=len(raw), mode=mode, sha256=sha(raw))
    parts, digest, total = [], hashlib.sha256(), 0
    with archive.open("rb") as stream:
        while raw := stream.read(2 << 20):
            name = "records.tar.xz.part" + str(len(parts)).zfill(3)
            (output / name).write_bytes(raw)
            parts.append(dict(name=name, bytes=len(raw), sha256=sha(raw)))
            digest.update(raw)
            total += len(raw)
    report = dict(schema="heptatorch.complete-retained-records.v1", archive_bytes=total,
        archive_sha256=digest.hexdigest(), parts=parts, files=files, files_count=len(files),
        total_file_bytes=sum(item["bytes"] for item in files.values()), spec_sha256=sha(spec_raw),
        external_fixed_input=spec.get("external_fixed_input"), native_executed=False, torch_executed=False)
    (output / "archive.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    archive.unlink()
    print(json.dumps({k: v for k, v in report.items() if k not in ("files", "parts")}, sort_keys=True))


if __name__ == "__main__":
    main()
