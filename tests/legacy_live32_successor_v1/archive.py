#!/usr/bin/env python3
"""Read the complete pinned, historical live32 archive without live Torch claims."""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile
import types

ARCHIVE = "evidence/common2019-live32-complete/complete.tar.xz"
ARCHIVE_SHA = "a3bf4c044d63646da5f882a3dd42fc16669f25a897c61dc1989623d555ce7b82"
ARCHIVE_BYTES = 12724772
MANIFEST = "evidence/common2019-live32-complete/files.json"
MANIFEST_SHA = "a6576536b9bb0175efdb676aa2021c1315c569f704c8eed9e2cc2b26eeefbc40"
MANIFEST_BYTES = 8637057
TOTAL_FILES = 21806
TOTAL_BYTES = 122205155
HISTORICAL_SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
HISTORICAL_IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
ORIGINAL = "run/qualification/native/original"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def stable_read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary single-link input: " + str(path))
    signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size,
                           s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    raw = path.read_bytes()
    need(signature(before) == signature(path.lstat()) and len(raw) == before.st_size,
         "stable complete input: " + str(path))
    pin = identity(raw)
    if expected:
        need(all(pin[k] == expected[k] for k in ("bytes", "sha256") if k in expected),
             "complete fixed input: " + str(path))
    return raw


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


class History:
    def __init__(self, repository, root):
        self.repository, self.root = Path(repository), Path(root)
        self.archive_raw = stable_read(self.repository / ARCHIVE,
            dict(bytes=ARCHIVE_BYTES, sha256=ARCHIVE_SHA))
        self.manifest_raw = stable_read(self.repository / MANIFEST,
            dict(bytes=MANIFEST_BYTES, sha256=MANIFEST_SHA))
        self.manifest = json.loads(self.manifest_raw)
        m = self.manifest
        need(m["schema"] == "heptatorch.original-live32.complete-raw-archive.v1"
             and m["total_files"] == TOTAL_FILES and m["total_bytes"] == TOTAL_BYTES,
             "entire fixed historical archive population")
        need(m["external_build"]["source_sha256"] == HISTORICAL_SOURCE
             and m["external_build"]["native_sha256"] == HISTORICAL_IMAGE
             and m["complete_117_build_artifacts_included"] is False
             and m["full_private_reference_binaries_included"] is False,
             "historical archive scope is explicit")
        self.rows = {}
        for row in m["files"]:
            name = row["path"]
            p = PurePosixPath(name)
            need(not p.is_absolute() and p.as_posix() == name
                 and all(part not in ("", ".", "..") for part in p.parts)
                 and name not in self.rows and row["mode"] in (0o600, 0o644, 0o700, 0o755),
                 "unique ordinary relative archive path")
            self.rows[name] = row
        need(len(self.rows) == TOTAL_FILES
             and sum(row["bytes"] for row in self.rows.values()) == TOTAL_BYTES,
             "whole manifest denominator")

    def restore(self):
        need(not self.root.exists(), "new exclusive historical capture directory")
        self.root.mkdir(parents=True, exist_ok=False)
        seen = set()
        with tarfile.open(fileobj=io.BytesIO(self.archive_raw), mode="r:xz") as archive:
            for member in archive:
                name = member.name
                need(member.isfile() and name not in seen,
                     "only unique ordinary archive members")
                seen.add(name)
                if name == "SOURCE_FILES.json":
                    raw = archive.extractfile(member).read()
                    need(raw == self.manifest_raw, "complete embedded manifest matches the pinned sidecar")
                    continue
                need(name in self.rows, "no undeclared archive member")
                row = self.rows[name]
                need(member.size == row["bytes"] and member.mode == row["mode"],
                     "exact archive member length and mode")
                raw = archive.extractfile(member).read()
                need(identity(raw) == {k: row[k] for k in ("bytes", "sha256")},
                     "complete archive member bytes: " + name)
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(raw)
                path.chmod(row["mode"])
        need(seen == set(self.rows) | {"SOURCE_FILES.json"}, "exact complete archive member census")
        return self.recheck()

    def read(self, name, expected=None):
        need(name in self.rows, "requested historical path is declared")
        path = self.root / name
        row = self.rows[name]
        need(stat.S_IMODE(path.lstat().st_mode) == row["mode"], "historical member mode unchanged")
        raw = stable_read(path, row)
        if expected:
            pin = identity(raw)
            need(all(pin[k] == expected[k] for k in ("bytes", "sha256") if k in expected),
                 "additional historical input pin")
        return raw

    def recheck(self):
        total = 0
        for name in self.rows:
            total += len(self.read(name))
        need(total == TOTAL_BYTES and len(self.rows) == TOTAL_FILES,
             "every full historical capture and source member read")
        need(stable_read(self.repository / ARCHIVE) == self.archive_raw
             and stable_read(self.repository / MANIFEST) == self.manifest_raw,
             "archive and independent manifest remain unchanged")
        return dict(schema="heptatorch.live32.historical-complete-archive-read.v1",
            archive=identity(self.archive_raw), manifest=identity(self.manifest_raw),
            files=TOTAL_FILES, bytes=TOTAL_BYTES, all_manifest_members_read=True,
            historical_source_sha256=HISTORICAL_SOURCE, historical_native_sha256=HISTORICAL_IMAGE,
            fresh_Torch_execution=False, historical_build_reexecuted=False,
            external_build_and_reference_binaries_present=False)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repository = Path(__file__).resolve().parents[2]
    result = History(repository, args.output.resolve()).restore()
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
