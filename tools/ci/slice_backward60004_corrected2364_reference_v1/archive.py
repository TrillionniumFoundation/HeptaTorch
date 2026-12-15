#!/usr/bin/env python3
"""Archive whole original reference output and a separately declared compact subset."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback

COMPACT_ROOTS = (
    "capture", "evidence", "reference-repository", "frozen-sources",
    "stage-processes", "source-before.json", "source-after.json",
    "production-recovery", "native-admission.json", "reference-comparison.json",
)
OMITTED_COMPACT_ROOTS = ("reference", "private-reference", "wheels", "production-originals")
PRODUCTION_ROOT = None


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    raw = encoded(value)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return dict(bytes=len(raw), sha256=sha(raw))


def physical(value):
    return [value.st_dev, value.st_ino, value.st_mode, value.st_nlink,
            value.st_size, value.st_mtime_ns, value.st_ctime_ns]


def normalized(name):
    path = PurePosixPath(name)
    need(name and "\\" not in name and not path.is_absolute()
         and str(path) == name and ".." not in path.parts, "ordinary relative archive name")
    return name


def source_path(root, name):
    parts = PurePosixPath(name).parts
    if parts[0] == "production-originals":
        need(PRODUCTION_ROOT is not None, "explicit additional production archive root")
        return PRODUCTION_ROOT.joinpath(*parts[1:])
    return root / name

def paths(root):
    found = []
    roots = [("", root)]
    if PRODUCTION_ROOT is not None and PRODUCTION_ROOT.exists():
        need(PRODUCTION_ROOT.resolve(strict=True) == PRODUCTION_ROOT and PRODUCTION_ROOT.is_dir()
             and not root.is_relative_to(PRODUCTION_ROOT) and not PRODUCTION_ROOT.is_relative_to(root)
             and not (root / "production-originals").exists(), "disjoint original restoration root")
        roots.append(("production-originals", PRODUCTION_ROOT))
        found.append(("production-originals", PRODUCTION_ROOT))
    for prefix, current_root in roots:
        for directory, subdirs, files in os.walk(current_root, followlinks=False):
            subdirs.sort()
            files.sort()
            for name in subdirs + files:
                path = Path(directory) / name
                local = str(path.relative_to(current_root))
                relative = normalized(prefix + "/" + local if prefix else local)
                found.append((relative, path))
    need(len({name for name, _ in found}) == len(found), "all original entries unique")
    return sorted(found)


def hash_file(path, expected):
    state, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == expected, "same original regular fd")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            size += len(block)
        need(physical(os.fstat(stream.fileno())) == expected, "stable entire original fd")
    need(physical(path.lstat()) == expected and size == expected[4], "whole stable original pathname")
    return dict(bytes=size, sha256=state.hexdigest())


def census(root, result):
    for name, path in paths(root):
        current = path.lstat()
        row = dict(source_path=str(path), physical=physical(current), mode=stat.S_IMODE(current.st_mode),
                   uid=current.st_uid, gid=current.st_gid)
        if stat.S_ISREG(current.st_mode):
            row.update(kind="file", **hash_file(path, row["physical"]))
        elif stat.S_ISDIR(current.st_mode):
            row.update(kind="directory")
        elif stat.S_ISLNK(current.st_mode):
            # Preserve link text as an observed artifact; never follow it.
            row.update(kind="symlink", target=os.readlink(path))
            need(physical(path.lstat()) == row["physical"], "stable original symbolic link")
        else:
            raise AssertionError("special output entry: " + name)
        result[name] = row
    return result


class EntireFile:
    def __init__(self, source):
        self.source = source
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, size=-1):
        raw = self.source.read(size)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def stamp(info, row):
    info.mode = row["mode"]
    info.uid = row["uid"]
    info.gid = row["gid"]
    info.uname = ""
    info.gname = ""
    ns = row["physical"][5]
    info.mtime = ns // 1000000000
    info.pax_headers = {"mtime": str(ns // 1000000000) + "." + f"{ns % 1000000000:09d}"}
    return info


def pack(root, output, members, declaration):
    manifest = encoded(declaration)
    with tarfile.open(output, "x:gz", format=tarfile.PAX_FORMAT, compresslevel=6) as archive:
        index = tarfile.TarInfo("input-census.json")
        index.mode = 0o644
        index.size = len(manifest)
        archive.addfile(index, io.BytesIO(manifest))
        for name, row in sorted(members.items()):
            path = source_path(root, name)
            need(physical(path.lstat()) == row["physical"], "original identity before archiving")
            info = stamp(tarfile.TarInfo("payload/" + normalized(name)), row)
            if row["kind"] == "directory":
                info.type = tarfile.DIRTYPE
                archive.addfile(info)
            elif row["kind"] == "symlink":
                need(os.readlink(path) == row["target"], "exact original link text")
                info.type = tarfile.SYMTYPE
                info.linkname = row["target"]
                archive.addfile(info)
            else:
                need(row["kind"] == "file", "ordinary complete retained file")
                info.type = tarfile.REGTYPE
                info.size = row["bytes"]
                with path.open("rb") as stream:
                    need(physical(os.fstat(stream.fileno())) == row["physical"],
                         "same fd for full archived bytes")
                    tracked = EntireFile(stream)
                    archive.addfile(info, tracked)
                    need(tracked.size == row["bytes"] and tracked.digest.hexdigest() == row["sha256"]
                         and not stream.read(1)
                         and physical(os.fstat(stream.fileno())) == row["physical"],
                         "all original bytes actually transported into archive")
            need(physical(path.lstat()) == row["physical"], "stable original after archival")
    fact = hash_file(output, physical(output.lstat()))
    return dict(path=str(output), **fact, input_entries=len(members),
                input_regular_files=sum(row["kind"] == "file" for row in members.values()),
                input_bytes=sum(row.get("bytes", 0) for row in members.values()),
                complete_input_census=dict(bytes=len(manifest), sha256=sha(manifest)))


def verify_archive(path, members, declaration):
    seen, total, count = set(), 0, 0
    with tarfile.open(path, "r:gz") as archive:
        first = archive.next()
        need(first is not None and first.name == "input-census.json" and first.isfile(),
             "literal first complete census member")
        stream = archive.extractfile(first)
        need(stream is not None and stream.read() == encoded(declaration),
             "entire archived census bytes")
        while (info := archive.next()) is not None:
            need(info.name.startswith("payload/"), "one explicit relative payload namespace")
            name = normalized(info.name[len("payload/"):])
            need(name in members and name not in seen, "exact complete archive population")
            seen.add(name)
            row = members[name]
            need(info.mode == row["mode"], "actual original file mode retained")
            if row["kind"] == "directory":
                need(info.isdir(), "directory type retained")
            elif row["kind"] == "symlink":
                need(info.issym() and info.linkname == row["target"], "original link type and text retained")
            else:
                need(info.isfile() and info.size == row["bytes"], "all original ordinary file bytes")
                stream = archive.extractfile(info)
                need(stream is not None, "whole original member stream")
                state, size = hashlib.sha256(), 0
                for block in iter(lambda: stream.read(1 << 20), b""):
                    state.update(block)
                    size += len(block)
                need(size == row["bytes"] and state.hexdigest() == row["sha256"],
                     "full independently reread archived file")
                total += size
                count += 1
    need(seen == set(members), "no omitted, duplicate or extra archival entry")
    return dict(entries=len(seen), regular_files=count, bytes=total, full_readback=True,
                symlink_targets_preserved_without_following=True, product_executed=False)


def main():
    global PRODUCTION_ROOT
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--production-root", type=Path, default=Path("/tmp/heptatorch_corrected2364_archive_recovery_ci_v1"))
    args = p.parse_args()
    PRODUCTION_ROOT = args.production_root.absolute()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated ordinary archive transport only")
    root = args.root.resolve(strict=True)
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_relative_to(root) and not root.is_relative_to(output),
         "new disjoint archive output directory")
    output.mkdir()
    result = dict(schema="heptatorch.slice60004.reference-artifacts.v1", status="RUNNING",
                  root=str(root), additional_roots={"production-originals": str(PRODUCTION_ROOT)}, output=str(output), argv=sys.argv, orig_argv=sys.orig_argv,
                  native_executed=False, Torch_executed=False, original_entries={})
    try:
        original = census(root, result["original_entries"])
        selected = {name: row for name, row in original.items()
                    if PurePosixPath(name).parts[0] in COMPACT_ROOTS}
        # Anything outside the declared compact roots remains in the complete archive.
        omitted = {name: row for name, row in original.items() if name not in selected}
        observed_top = {PurePosixPath(name).parts[0] for name in original}
        result["missing_expected_compact_roots"] = sorted(set(COMPACT_ROOTS) - observed_top)
        result["compact_omitted_top_roots"] = sorted({PurePosixPath(name).parts[0] for name in omitted})
        need(set(result["compact_omitted_top_roots"]) <= set(OMITTED_COMPACT_ROOTS),
             "compact omissions are installation/wheel trees or original production bytes fully retained by frozen carriers")
        declaration = dict(schema="heptatorch.complete-original-reference-archive.v1",
            root=str(root), additional_roots={"production-originals": str(PRODUCTION_ROOT)}, entries=original, missing_expected_compact_roots=result["missing_expected_compact_roots"],
            original_partial_failure_preserved=True, numerical_qualification_not_inferred=True)
        compact_declaration = dict(schema="heptatorch.explicit-compact-reference-archive.v1",
            root=str(root), additional_roots={"production-originals": str(PRODUCTION_ROOT)}, entries=selected, complete_original_census=original,
            omitted_entries=sorted(omitted), declared_compact_roots=list(COMPACT_ROOTS),
            explicit_omitted_roots=list(OMITTED_COMPACT_ROOTS),
            missing_expected_compact_roots=result["missing_expected_compact_roots"],
            all_original_observations_and_processes_included=True,
            omitted_full_binaries_are_in_separate_full_archive=True)
        result["full"] = pack(root, output / "full-reference.tar.gz", original, declaration)
        result["full_readback"] = verify_archive(Path(result["full"]["path"]), original, declaration)
        result["compact"] = pack(root, output / "compact-reference.tar.gz", selected, compact_declaration)
        result["compact_readback"] = verify_archive(Path(result["compact"]["path"]), selected, compact_declaration)
        need({name for name, _ in paths(root)} == set(original), "source namespace unchanged after both archives")
        for name, row in original.items():
            path = source_path(root, name)
            need(physical(path.lstat()) == row["physical"], "all original identities unchanged after transport")
            if row["kind"] == "symlink":
                need(os.readlink(path) == row["target"], "same un-followed original symbolic link")
        result["status"] = "PASS_COMPLETE_AND_EXPLICIT_COMPACT_ARCHIVE"
    except BaseException as error:
        result.update(status="FAIL_ARCHIVE_ORIGINALS_RETAINED",
                      exception_type=type(error).__name__, message=str(error),
                      traceback=traceback.format_exc())
        raise
    finally:
        save(output / "archive-report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "full", "compact",
        "full_readback", "compact_readback", "missing_expected_compact_roots")}, sort_keys=True))


if __name__ == "__main__":
    main()
