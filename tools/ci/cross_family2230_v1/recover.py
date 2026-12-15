#!/usr/bin/env python3
"""Recover fixed source inputs; verify every original archive member without executing images."""
import argparse, ast, hashlib, io, json, stat, sys, tarfile, traceback
from pathlib import Path, PurePosixPath

PARTS = (
    ("complete.tar.xz.part-000", 67108864, "de0d37dde854e25bea9cd4379dc7842b63ee02c2e154ddebfe6f893f6c27b300"),
    ("complete.tar.xz.part-001", 35768384, "67fe4bea4cf4b3e3130abd8261adedb9dab6a1c867082f5b7aa40806e76637ca"),
)
ARCHIVE_SHA = "d3a1a3b7bca436fc353c02547ef2970b6d57e3e0a3973506183ac4c3cd4f4641"
MANIFEST_SHA = "27fc8619caf5e1afa3befa8276e303fb76cac1185e2a978078d2c62fbb989dad"
STAGING_SHA = "82eb3ad4c1a60b9fbae497dbf6975c42cc617d23c9dae54033a510a30398cec7"
HISTORICAL_SHA = "50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102"
HISTORICAL = "external-build-inputs/0-original1572.hepta"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(), "ordinary singly linked input")
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1 << 20):
            h.update(block)
    b = path.lstat()
    need(all(getattr(a, k) == getattr(b, k) for k in
             ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")), "stable whole input")
    return dict(bytes=b.st_size, sha256=h.hexdigest(), mode=stat.S_IMODE(b.st_mode))

class JoinedParts(io.RawIOBase):
    def __init__(self, paths):
        super().__init__()
        self.paths, self.stream = iter(paths), None
    def readable(self):
        return True
    def readinto(self, buffer):
        while True:
            if self.stream is None:
                path = next(self.paths, None)
                if path is None:
                    return 0
                self.stream = path.open("rb")
            n = self.stream.readinto(buffer)
            if n:
                return n
            self.stream.close()
            self.stream = None
    def close(self):
        if self.stream is not None:
            self.stream.close()
        super().close()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B without optimization")
    original, out = args.archive_root.resolve(strict=True), args.output.absolute()
    need(out == out.resolve() and not out.exists(), "new canonical output")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.unified2191.ci.source-recovery.v1", status="RUNNING",
                  archive_inputs={}, text_source_only=True, inherited_native_executed=False,
                  tests_executed=False, ci_runtime_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        mp = original / "files.json"
        mi = identity(mp)
        need(mi["bytes"] == 39324075 and mi["sha256"] == MANIFEST_SHA, "entire pinned archive manifest")
        report["archive_inputs"]["files.json"] = mi
        mb = mp.read_bytes()
        manifest = json.loads(mb)
        rows = manifest["files"]
        need(len(rows) == manifest["total_files"] == 93624 and
             sum(r["bytes"] for r in rows) == manifest["total_bytes"] == 592613668, "complete original population")
        expected = {}
        for row in rows:
            name = row["path"]
            p = PurePosixPath(name)
            need(not p.is_absolute() and ".." not in p.parts and p.as_posix() == name and
                 name not in expected and name != "SOURCE_FILES.json", "unique confined original member")
            expected[name] = row
        joined = hashlib.sha256()
        for name, size, sha in PARTS:
            p = original / name
            actual = identity(p)
            need(actual["bytes"] == size and actual["sha256"] == sha, "entire pinned archive part")
            report["archive_inputs"][name] = actual
            with p.open("rb") as stream:
                while block := stream.read(1 << 20):
                    joined.update(block)
        need(joined.hexdigest() == ARCHIVE_SHA, "whole concatenated XZ identity")
        seen, recovered, original_bytes = set(), [], 0
        with JoinedParts([original / r[0] for r in PARTS]) as parts:
            with tarfile.open(fileobj=parts, mode="r|xz") as tar:
                for member in tar:
                    name = member.name
                    need(name not in seen and member.isfile() and not member.islnk() and not member.issym(),
                         "unique regular archive member")
                    seen.add(name)
                    if name == "SOURCE_FILES.json":
                        row = dict(bytes=len(mb), sha256=MANIFEST_SHA, mode=0o644)
                    else:
                        need(name in expected, "declared member")
                        row = expected[name]
                        original_bytes += member.size
                    need(member.size == row["bytes"] and member.mode == row["mode"], "whole member size and mode")
                    target = None
                    if name.startswith("source/") or name == HISTORICAL:
                        rel = name if name.startswith("source/") else "historical/original1572.hepta"
                        target = out / rel
                        need(target.is_relative_to(out) and not target.exists(), "unique confined text output")
                        target.parent.mkdir(parents=True, exist_ok=True)
                    digest, size = hashlib.sha256(), 0
                    stream = tar.extractfile(member)
                    need(stream is not None, "member stream")
                    destination = target.open("xb") if target else None
                    try:
                        while block := stream.read(1 << 20):
                            digest.update(block)
                            size += len(block)
                            if destination is not None:
                                destination.write(block)
                    finally:
                        stream.close()
                        if destination is not None:
                            destination.close()
                    need(size == row["bytes"] and digest.hexdigest() == row["sha256"], "full member bytes: " + name)
                    if target:
                        target.chmod(member.mode)
                        actual = identity(target)
                        need(actual == {k: row[k] for k in ("bytes", "sha256", "mode")}, "whole recovered file")
                        recovered.append(dict(path=target.relative_to(out).as_posix(), **actual))
        need(seen == set(expected) | {"SOURCE_FILES.json"} and len(seen) == 93625 and
             original_bytes == 592613668, "all original members fully read without sampling")
        sp = out / "source/unified2191-layout-staging.json"
        need(identity(sp)["sha256"] == STAGING_SHA, "fixed 491-source staging manifest")
        stage = json.loads(sp.read_bytes())
        need(len(stage["files"]) == 491, "complete tested source population")
        syntax = 0
        for name, row in stage["files"].items():
            p = out / "source" / name
            need(identity(p) == {k: row[k] for k in ("bytes", "sha256", "mode")}, "entire source input")
            if name.endswith(".py"):
                ast.parse(p.read_bytes(), filename=name)
                syntax += 1
        historical = identity(out / "historical/original1572.hepta")
        need(historical["bytes"] == 5143093 and historical["sha256"] == HISTORICAL_SHA, "exact historical source")
        for name, row in report["archive_inputs"].items():
            need(identity(original / name) == row, "archive input unchanged after full readback")
        report.update(status="PASS_COMPLETE_TEXT_SOURCE_RECOVERY", archive_sha256=ARCHIVE_SHA,
                      original_files=93624, original_bytes=original_bytes, tar_members=93625,
                      complete_member_readback=True, source_files=491, python_sources_parsed=syntax,
                      historical=historical, recovered=recovered)
    except BaseException as error:
        report.update(status="FAIL_TEXT_SOURCE_RECOVERY", error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        (out / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source_files", "tar_members",
          "original_bytes", "inherited_native_executed")}, sort_keys=True))

if __name__ == "__main__":
    main()
