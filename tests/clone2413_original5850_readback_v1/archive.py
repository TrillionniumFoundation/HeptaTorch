#!/usr/bin/env python3
"""Restore the immutable clone5850 archive without rewriting reports."""
import argparse
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import zipfile

ORIGINAL_ROOT = Path("/home/runner/work/HeptaTorch/HeptaTorch")
ORIGINAL_TEMP = Path("/home/runner/work/_temp/hia-clone2413-triangle-resources")
ARTIFACT = {"id":16967703480,"run_id":49713170190,"head_sha":"3dea3b6685d8b2f0cb7af0806266e84fc163eedf","bytes":2501254249,"sha256":"fa5dcf024452774254c0dbc8357de5daf59050e4003b668f1e64e23ba8ac223f"}
TAR = {"bytes":5280778240,"members":188962,"sha256":"7a02b85b613fac8bbbc64c86f5e634bdf4b909402b679402ca5c29f19faa1ce7"}
REQUESTED = ["runner-temp/hia-clone2413-triangle-resources/" + n for n in ("application", "toolchain", "linker32", "linker16", "private-reference", "evidence")] + ["workspace/" + n for n in ("tools", "tests", "compatibility", "validation", "reports", ".github/workflows")]

def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def safe(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and not any(part in (".", "..") for part in path.parts) and "\0" not in name,
         "normalized contained original member")
    return path


class DigestReader:
    def __init__(self, stream):
        self.stream, self.digest, self.size = stream, hashlib.sha256(), 0

    def read(self, size=-1):
        raw = self.stream.read(size)
        self.digest.update(raw)
        self.size += len(raw)
        return raw


def physical(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_nlink, info.st_uid, info.st_gid)


def file_identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary retained file: " + str(path))
    with path.open("rb") as source:
        reader = DigestReader(source)
        while reader.read(1 << 20):
            pass
    need(physical(before) == physical(path.lstat()), "retained file remains stable")
    return dict(bytes=reader.size, sha256=reader.digest.hexdigest())


def target(name):
    path = safe(name)
    need(any(name == prefix or name.startswith(prefix + "/") for prefix in REQUESTED),
         "member lies in one of the twelve exact original selections")
    if path.parts[0] == "workspace":
        root, suffix = ORIGINAL_ROOT, path.parts[1:]
    else:
        need(path.parts[:2] == ("runner-temp", ORIGINAL_TEMP.name),
             "one exact original temporary tree")
        root, suffix = ORIGINAL_TEMP, path.parts[2:]
    result = root.joinpath(*suffix)
    need(result == result.absolute() and result.is_relative_to(root),
         "original absolute path without report rewriting")
    return result


def parents(path):
    need(path.is_relative_to(ORIGINAL_ROOT) or path.is_relative_to(ORIGINAL_TEMP),
         "restore only below exact original trees")
    root = ORIGINAL_ROOT if path.is_relative_to(ORIGINAL_ROOT) else ORIGINAL_TEMP
    cursor = root
    if not cursor.exists():
        cursor.mkdir()
    need(cursor.is_dir() and not cursor.is_symlink(), "ordinary exact restoration root")
    for component in path.relative_to(root).parts[:-1]:
        cursor /= component
        if not cursor.exists():
            cursor.mkdir()
        need(cursor.is_dir() and not cursor.is_symlink(), "no symlink in restoration parent")


def recheck(manifest):
    expected = {row["path"]: row for row in manifest["members"]}
    actual = set()
    for name in REQUESTED:
        root = target(name)
        need(root.is_dir() and not root.is_symlink(), "complete restored selection")
        actual.add(name)
        for directory, dirs, files in os.walk(root, topdown=True, followlinks=False):
            for child in dirs + files:
                path = Path(directory) / child
                actual.add(name + "/" + path.relative_to(root).as_posix())
    need(actual == set(expected), "exact restored census without new or missing evidence: " +
         json.dumps(dict(expected_count=len(expected), actual_count=len(actual),
                         missing=sorted(set(expected) - actual),
                         unexpected=sorted(actual - set(expected)),
                         per_requested_root={prefix: dict(
                             expected_count=sum(name == prefix or name.startswith(prefix + "/") for name in expected),
                             actual_count=sum(name == prefix or name.startswith(prefix + "/") for name in actual),
                             missing=sorted(name for name in set(expected) - actual
                                            if name == prefix or name.startswith(prefix + "/")),
                             unexpected=sorted(name for name in actual - set(expected)
                                               if name == prefix or name.startswith(prefix + "/")))
                             for prefix in REQUESTED}),
                    sort_keys=True, separators=(",", ":"), allow_nan=False))
    files, total = 0, 0
    for name, row in expected.items():
        path = target(name)
        info = path.lstat()
        need(stat.S_IMODE(info.st_mode) == int(row["mode"], 8)
             and info.st_mtime_ns == row["mtime_ns"],
             "retained original mode and nanosecond modification time")
        if row["kind"] == "directory":
            need(stat.S_ISDIR(info.st_mode), "retained directory kind")
        elif row["kind"] == "symlink":
            need(stat.S_ISLNK(info.st_mode) and os.readlink(path) == row["target"]
                 and hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest() == row["target_sha256"],
                 "retained symlink target bytes")
        else:
            need(file_identity(path) == dict(bytes=row["size"], sha256=row["sha256"]),
                 "every retained regular file byte and SHA-256")
            if "hardlink_to" in row:
                peer = target(row["hardlink_to"]).stat()
                need((info.st_dev, info.st_ino) == (peer.st_dev, peer.st_ino),
                     "retained exact hardlink relationship")
            files += 1
            total += row["size"]
    return dict(members=len(actual), files=files, complete_logical_file_bytes=total,
                every_original_member_unchanged=True, every_original_hardlink_preserved=True,
                original_mode_and_mtime_ns_restored=True,
                original_inode_numbers_or_ctime_restored_claimed=False,
                original_uid_gid_verified_in_archive=True)


def restore(archive, metadata_path, output):
    need(not ORIGINAL_TEMP.exists() and not ORIGINAL_TEMP.is_symlink(),
         "fresh original absolute temporary tree")
    need(ORIGINAL_ROOT.is_dir() and not ORIGINAL_ROOT.is_symlink(),
         "exact original source checkout is present")
    need(output == output.absolute() == output.resolve() and not output.exists()
         and not output.is_relative_to(ORIGINAL_ROOT) and not output.is_relative_to(ORIGINAL_TEMP),
         "fresh canonical report directory outside both original trees")
    need(all(path == path.resolve(strict=True) and not path.is_relative_to(ORIGINAL_ROOT)
             and not path.is_relative_to(ORIGINAL_TEMP) for path in (archive, metadata_path)),
         "original ZIP and metadata stay outside both restored trees")
    before = archive.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_size == ARTIFACT["bytes"],
         "whole original artifact extent")
    need(file_identity(archive) == dict(bytes=ARTIFACT["bytes"], sha256=ARTIFACT["sha256"]),
         "whole original artifact SHA-256")
    metadata_raw = metadata_path.read_bytes()
    metadata_identity = identity(metadata_raw)
    need(file_identity(metadata_path) == metadata_identity, "same complete official metadata bytes")
    metadata = json.loads(metadata_raw)
    need(metadata["id"] == ARTIFACT["id"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and not metadata["expired"]
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "exact official original artifact run and head")
    seen, regular, links, modes = set(), {}, [], {}
    with zipfile.ZipFile(archive) as zipped:
        names = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
        infos = zipped.infolist()
        need(len(infos) == len(names) and {row.filename for row in infos} == names
             and all(not row.is_dir() and not (row.flag_bits & 1) for row in infos),
             "entire four-member unencrypted original ZIP")
        need(zipped.getinfo("manifest.json").file_size <= 256 << 20, "bounded full original manifest")
        manifest_raw = zipped.read("manifest.json")
        manifest = json.loads(manifest_raw)
        need(zipped.read("SHA256SUMS").decode("ascii").splitlines() == [
            TAR["sha256"] + "  native-evidence.tar",
            identity(manifest_raw)["sha256"] + "  manifest.json"],
            "whole TAR and manifest checksum receipt")
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and manifest["missing_inputs"] == []
             and manifest["archive"] == dict(path="native-evidence.tar", size=TAR["bytes"], sha256=TAR["sha256"])
             and manifest["source_roots"] == dict(workspace=str(ORIGINAL_ROOT), **{"runner-temp": str(ORIGINAL_TEMP.parent)})
             and manifest["requested_inputs"] == REQUESTED,
             "complete original selections and absolute source roots")
        index = {row["path"]: row for row in manifest["members"]}
        need(len(index) == len(manifest["members"]) == TAR["members"], "all original188962 manifest members")
        with zipped.open("native-evidence.tar") as packed:
            stream = DigestReader(packed)
            with tarfile.open(fileobj=stream, mode="r|") as tar:
                for info in tar:
                    safe(info.name)
                    need(info.name in index and info.name not in seen, "every original member exactly once")
                    seen.add(info.name)
                    row, path = index[info.name], target(info.name)
                    need(info.mode == int(row["mode"], 8)
                         and info.uid == row["uid"] and info.gid == row["gid"]
                         and Decimal(info.pax_headers["mtime"]) * 1_000_000_000 == row["mtime_ns"],
                         "every archive mode uid gid and nanosecond timestamp")
                    parents(path)
                    modes[info.name] = row

                    if info.isdir():
                        need(row["kind"] == "directory", "exact original directory kind")
                        if not path.exists():
                            path.mkdir()
                        need(path.is_dir() and not path.is_symlink(), "ordinary restored directory")
                    elif info.issym():
                        need(row["kind"] == "symlink" and info.linkname == row["target"]
                             and hashlib.sha256(os.fsencode(info.linkname)).hexdigest() == row["target_sha256"],
                             "complete original symlink target")
                        if os.path.lexists(path):
                            need(path.is_symlink() and os.readlink(path) == info.linkname,
                                 "existing source symlink equals original archive")
                        else:
                            os.symlink(info.linkname, path)
                    elif info.islnk():
                        safe(info.linkname)
                        need(row["kind"] == "file" and info.linkname == row["hardlink_to"]
                             and info.linkname in index, "complete contained original hardlink")
                        links.append(info.name)
                    else:
                        need(info.isfile() and row["kind"] == "file" and info.size == row["size"],
                             "every ordinary original file extent")
                        payload = tar.extractfile(info)
                        need(payload is not None, "complete original file stream")
                        incoming = DigestReader(payload)
                        existing = os.path.lexists(path)
                        if existing:
                            need(path.is_file() and not path.is_symlink(), "ordinary existing source")
                        with path.open("rb" if existing else "xb") as restored:
                            while True:
                                chunk = incoming.read(1 << 20)
                                if not chunk:
                                    break
                                if existing:
                                    need(restored.read(len(chunk)) == chunk,
                                         "exact original checkout matches every archive byte")
                                else:
                                    restored.write(chunk)
                            if existing:
                                need(restored.read(1) == b"", "existing original source EOF")
                        fact = dict(bytes=incoming.size, sha256=incoming.digest.hexdigest())
                        need(fact == dict(bytes=row["size"], sha256=row["sha256"]),
                             "complete original regular member SHA-256")
                        regular[info.name] = fact
            while stream.read(1 << 20):
                pass
            need(stream.size == TAR["bytes"] and stream.digest.hexdigest() == TAR["sha256"],
                 "entire sequential TAR checksum including padding and EOF")
        need(seen == set(index), "all188962 original members consumed")

        for name in links:
            row, at, chain = index[name], name, set()
            while at not in regular:
                need(at not in chain and at in index and "hardlink_to" in index[at],
                     "original hardlink resolves within complete archive")
                chain.add(at)
                at = index[at]["hardlink_to"]
            need(regular[at] == dict(bytes=row["size"], sha256=row["sha256"]),
                 "every hardlink complete original content")
            path, peer = target(name), target(at)
            if os.path.lexists(path):
                left, right = path.lstat(), peer.lstat()
                need(stat.S_ISREG(left.st_mode) and
                     (left.st_dev, left.st_ino) == (right.st_dev, right.st_ino),
                     "existing hardlink is exactly original relationship")
            else:
                os.link(peer, path, follow_symlinks=False)
        for name in sorted(modes, key=lambda key: len(safe(key).parts), reverse=True):
            row, path = modes[name], target(name)
            if row["kind"] != "symlink":
                os.chmod(path, int(row["mode"], 8), follow_symlinks=False)
            os.utime(path, ns=(row["mtime_ns"], row["mtime_ns"]), follow_symlinks=False)
        native_readback = zipped.read("native-member-readback.json")
    need(physical(before) == physical(archive.lstat()), "original ZIP unchanged after restoration")
    need(metadata_path.read_bytes() == metadata_raw
         and file_identity(metadata_path) == metadata_identity,
         "whole verified official metadata remains unchanged")
    check = recheck(manifest)
    output.mkdir()
    for name, raw in (("original-manifest.json", manifest_raw),
                      ("original-native-member-readback.json", native_readback)):
        with (output / name).open("xb") as stream:
            stream.write(raw)
    result = dict(schema="heptatorch.clone5850.complete-original-archive-restoration.v1",
        status="PASS_COMPLETE_ORIGINAL_CLONE5850_ARCHIVE_RESTORATION",
        artifact=ARTIFACT, archive=TAR, original_artifact_metadata=metadata_identity,
        original_manifest=identity(manifest_raw), **check,
        original_producer_run_conclusion="failure", producer_reports_rewritten=False,
        compiler_or_native_or_torch_executed=False, full_pytorch_rewrite_complete=False)
    dump(output / "report.json", result)
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return manifest, result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    restore(args.zip.resolve(strict=True), args.metadata.resolve(strict=True), args.output.absolute())


if __name__ == "__main__":
    main()
