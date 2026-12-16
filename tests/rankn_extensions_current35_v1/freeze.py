#!/usr/bin/env python3
"""Copy the explicit Current35 source dependencies into an independent frozen tree."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("ordinary source file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    if any(getattr(before, key) != getattr(after, key) for key in fields) or len(raw) != before.st_size:
        raise ValueError("source changed during complete read: " + str(path))
    return raw, before


def pin(raw, state):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), mode=stat.S_IMODE(state.st_mode))


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--repository", type=Path, default=ROOT)
    for name in ("install-report", "output", "manifest"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    repository = a.repository.resolve(strict=True)
    output, manifest = a.output.absolute(), a.manifest.absolute()
    if output.is_relative_to(repository) or manifest.is_relative_to(output):
        p.error("the independent source tree and its separate manifest must be outside the repository")
    package = repository / "tests/rankn_extensions_current35_v1"
    listing, _ = read(package / "source-files.txt")
    names = [line for line in listing.decode().splitlines() if line and not line.startswith("#")]
    if len(names) != len(set(names)) or any(Path(n).is_absolute() or ".." in Path(n).parts for n in names):
        p.error("unique repository-relative source paths required")
    names.extend(str(path.relative_to(repository)) for path in package.iterdir()
                 if path.is_file() and path.suffix in (".py", ".json", ".txt", ".md"))
    origins = {name: repository / name for name in set(names)}
    origins["build/pytorch-install.json"] = a.install_report.resolve(strict=True)
    output.mkdir(parents=True, exist_ok=False)
    if manifest.exists():
        p.error("fresh separate manifest path required")
    records = {}
    for name, source in sorted(origins.items()):
        raw, state = read(source)
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        target.chmod(stat.S_IMODE(state.st_mode))
        copied, target_state = read(target)
        if copied != raw or pin(copied, target_state) != pin(raw, state):
            raise ValueError("complete copied bytes and mode must agree")
        if (state.st_dev, state.st_ino) == (target_state.st_dev, target_state.st_ino):
            raise ValueError("source snapshot must have independent inodes")
        records[name] = dict(source=str(source), **pin(raw, state))
    for name, expected in records.items():
        for path in (Path(expected["source"]), output / name):
            raw, state = read(path)
            if pin(raw, state) != {key: expected[key] for key in ("bytes", "sha256", "mode")}:
                raise ValueError("whole source input changed after copying: " + str(path))
    result = dict(schema="heptatorch.current35.independent-source-snapshot.v1",
                  status="PASS_COMPLETE_SELECTED_SOURCE_COPY", source_root=str(repository), snapshot=str(output),
                  file_count=len(records), bytes=sum(row["bytes"] for row in records.values()),
                  files=records, all_bytes_and_modes_equal=True, independent_inodes=True,
                  original_install_report_copied_unchanged=True, historical_result_transferred=False)
    with manifest.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "files"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
