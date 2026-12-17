#!/usr/bin/env python3
"""Verify every byte of a same-run evidence artifact before exact-root restoration or pure inspection."""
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

ZIP_MEMBERS = {"native-evidence.tar", "manifest.json", "SHA256SUMS", "native-member-readback.json"}
MAX_ZIP = 32 << 30
MAX_TAR = 64 << 30
MAX_MANIFEST = 256 << 20
PURPOSES = {"session-group-production", "auxiliary-production", "join-session-group", "join-auxiliary", "join-pure-readback"}


def need(ok, reason):
    if not ok:
        raise AssertionError("complete binary-family artifact transport: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def digest_file(path, physical=False):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary file, not an indirect target")
    digest, size = hashlib.sha256(), 0
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        started = os.fstat(stream.fileno())
        need(stable_fields(started) == stable_fields(before), "open file is the entire lstat file")
        while block := stream.read(1 << 20):
            size += len(block)
            digest.update(block)
        need(stable_fields(os.fstat(stream.fileno())) == stable_fields(before),
             "complete file stable through EOF")
    after = path.lstat()
    need(stable_fields(before) == stable_fields(after) and size == before.st_size,
         "whole source inode, extent, mode and timestamps stable")
    row = dict(bytes=size, sha256=digest.hexdigest())
    if physical:
        row.update(mode=stat.S_IMODE(before.st_mode), device=before.st_dev, inode=before.st_ino,
                   mtime_ns=before.st_mtime_ns, ctime_ns=before.st_ctime_ns)
    return row


def stable_fields(value):
    return tuple(getattr(value, key) for key in (
        "st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_mtime_ns", "st_ctime_ns"))


def normalized(value):
    need(type(value) is str and value and "\0" not in value, "nonempty complete path text")
    parsed = PurePosixPath(value)
    need(not parsed.is_absolute() and str(parsed) == value
         and not any(part in ("", ".", "..") for part in parsed.parts),
         "one normalized relative archive path")
    return parsed


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


class WholeStream:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, count=-1):
        value = self.stream.read(count)
        self.digest.update(value)
        self.size += len(value)
        return value

    def finish(self):
        while self.read(1 << 20):
            pass
        return dict(bytes=self.size, sha256=self.digest.hexdigest())


def roots_and_members(manifest, purpose):
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only"
         and manifest["missing_inputs"] == [],
         "a complete producer bundle, never a partial failed numerical population")
    roots = manifest["source_roots"]
    need(set(roots) == {"workspace", "runner-temp"}, "both complete original absolute roots")
    expected = {"workspace": os.environ["GITHUB_WORKSPACE"], "runner-temp": os.environ["RUNNER_TEMP"]}
    for label, value in roots.items():
        path = Path(value)
        need(path.is_absolute() and str(path.resolve(strict=True)) == value
             and path.is_dir() and str(Path(expected[label]).resolve(strict=True)) == value,
             "preserve the exact original absolute root: " + label)
    need(not Path(roots["workspace"]).is_relative_to(Path(roots["runner-temp"]))
         and not Path(roots["runner-temp"]).is_relative_to(Path(roots["workspace"])),
         "workspace and runner-temp roots do not overlap")
    selections = [normalized(name) for name in manifest["requested_inputs"]]
    need(selections and len(set(selections)) == len(selections),
         "entire distinct original requested input population")
    for index, value in enumerate(selections):
        need(len(value.parts) >= 2 and value.parts[0] in roots,
             "every original selection is below one exact root")
        need(all(not value.is_relative_to(other) and not other.is_relative_to(value)
                 for other in selections[:index]), "original requested subtrees do not overlap")
    members = {}
    for row in manifest["members"]:
        name = row["path"]
        path = normalized(name)
        need(name not in members and len(path.parts) >= 2 and path.parts[0] in roots
             and any(path == selected or path.is_relative_to(selected) for selected in selections),
             "every unique complete member belongs to one original selection")
        need(type(row["uid"]) is int and type(row["gid"]) is int
             and type(row["mtime_ns"]) is int and type(row["mode"]) is str
             and 0 <= int(row["mode"], 8) <= 0o7777,
             "complete exact owner, mode and nanosecond metadata")
        base = {"path", "mode", "uid", "gid", "mtime_ns", "kind"}
        if row["kind"] == "file":
            need(set(row) in (base | {"size", "sha256"}, base | {"size", "sha256", "hardlink_to"})
                 and type(row["size"]) is int and 0 <= row["size"] <= MAX_TAR
                 and type(row["sha256"]) is str and len(row["sha256"]) == 64
                 and all(c in "0123456789abcdef" for c in row["sha256"]),
                 "entire ordinary file identity and optional original hardlink")
            if "hardlink_to" in row:
                linked = members.get(row["hardlink_to"])
                need(linked is not None and linked["kind"] == "file" and "hardlink_to" not in linked
                     and all(row[key] == linked[key] for key in ("size", "sha256", "mode", "uid", "gid", "mtime_ns")),
                     "hardlink points backward to its complete identical first ordinary file")
        elif row["kind"] == "symlink":
            need(set(row) == base | {"target", "target_sha256"} and type(row["target"]) is str
                 and row["target"] and "\0" not in row["target"]
                 and hashlib.sha256(os.fsencode(row["target"])).hexdigest() == row["target_sha256"],
                 "entire original symlink text, without reading or rewriting its target")
        else:
            need(row["kind"] == "directory" and set(row) == base,
                 "only original ordinary files, directories and links are evidence")
        for parent in path.parents:
            if str(parent) in members:
                need(members[str(parent)]["kind"] == "directory", "no archive member traverses a link or file")
        members[name] = row
    need(members and sum(row["kind"] == "file" for row in members.values()) > 0,
         "complete nonempty member inventory")
    for name, row in members.items():
        for parent in normalized(name).parents:
            if str(parent) in members:
                need(members[str(parent)]["kind"] == "directory", "complete member graph contains no indirect parent")
    return roots, members


def header_matches(info, row):
    expected = normalized(row["path"])
    need(info.name.rstrip("/") == str(expected) and info.mode == int(row["mode"], 8)
         and info.uid == row["uid"] and info.gid == row["gid"]
         and not getattr(info, "sparse", None)
         and set(info.pax_headers) <= {"path", "linkpath", "mtime"},
         "all original TAR names, modes, ownership and ordinary PAX metadata")
    timestamp = Decimal(info.pax_headers.get("mtime", str(info.mtime))) * 1_000_000_000
    need(timestamp == row["mtime_ns"], "every exact original nanosecond timestamp")
    if row["kind"] == "directory":
        need(info.type == tarfile.DIRTYPE and info.size == 0, "exact empty directory header")
    elif row["kind"] == "symlink":
        need(info.type == tarfile.SYMTYPE and info.size == 0 and info.linkname == row["target"],
             "entire symlink target and zero payload")
    elif "hardlink_to" in row:
        need(info.type == tarfile.LNKTYPE and info.size == 0 and info.linkname == row["hardlink_to"],
             "entire prior hardlink target and zero inline payload")
    else:
        need(info.type == tarfile.REGTYPE and info.size == row["size"],
             "complete regular-file extent from the original manifest")


def parse_tar(archive, manifest, members, visitor=None):
    seen = []
    with archive.open("native-evidence.tar", "r") as zipped:
        stream = WholeStream(zipped)
        with tarfile.open(fileobj=stream, mode="r|") as tar:
            for info in tar:
                name = info.name.rstrip("/")
                need(len(seen) < len(members) and name == manifest["members"][len(seen)]["path"],
                     "every TAR member appears once in its entire original order")
                row = members[name]
                header_matches(info, row)
                source = tar.extractfile(info) if row["kind"] == "file" and "hardlink_to" not in row else None
                digest, size = hashlib.sha256(), 0
                sink = visitor("begin", row, None) if visitor is not None else None
                try:
                    if source is not None:
                        while block := source.read(1 << 20):
                            digest.update(block)
                            size += len(block)
                            if sink is not None:
                                sink.write(block)
                        need(size == row["size"] and digest.hexdigest() == row["sha256"],
                             "every original ordinary file completely read and hashed through EOF")
                    if visitor is not None:
                        visitor("end", row, sink)
                finally:
                    if source is not None:
                        source.close()
                    if sink is not None:
                        sink.close()
                seen.append(name)
        whole = stream.finish()
    need(seen == list(members) and whole == dict(bytes=manifest["archive"]["size"],
                                               sha256=manifest["archive"]["sha256"]),
         "entire TAR, all headers, padding, data and trailing bytes through ZIP CRC/EOF")
    return whole


def contained_path(name, roots):
    parts = normalized(name).parts
    root = Path(roots[parts[0]])
    path = root.joinpath(*parts[1:])
    need(path.is_relative_to(root), "restored path remains below its exact declared root")
    cursor = root
    for part in parts[1:-1]:
        cursor /= part
        if os.path.lexists(cursor):
            need(cursor.is_dir() and not cursor.is_symlink(), "restoration does not traverse an existing symlink")
        else:
            cursor.mkdir(mode=0o755)
    return path


def restore(archive, manifest, roots, members):
    directories, existing = [], []
    def visit(event, row, sink):
        path = contained_path(row["path"], roots)
        if event == "begin":
            if row["kind"] == "directory":
                if os.path.lexists(path):
                    need(path.is_dir() and not path.is_symlink(), "ordinary existing destination directory")
                else:
                    path.mkdir(mode=0o700)
                directories.append((path, row))
            elif row["kind"] == "symlink":
                if os.path.lexists(path):
                    need(path.is_symlink() and os.readlink(path) == row["target"],
                         "existing symlink is exactly the original link text")
                else:
                    os.symlink(row["target"], path)
            elif "hardlink_to" in row:
                target = contained_path(row["hardlink_to"], roots)
                need(target.is_file() and not target.is_symlink(), "original first hardlink target already exists")
                if os.path.lexists(path):
                    need(not path.is_symlink() and os.path.samefile(path, target),
                         "an existing hardlink retains the exact original sharing relation")
                else:
                    os.link(target, path, follow_symlinks=False)
            elif os.path.lexists(path):
                need(digest_file(path) == dict(bytes=row["size"], sha256=row["sha256"])
                     and stat.S_IMODE(path.lstat().st_mode) == int(row["mode"], 8),
                     "never replace a different existing checkout or evidence file")
                existing.append(row["path"])
            else:
                descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                return os.fdopen(descriptor, "wb")
            return None
        if sink is not None:
            sink.flush()
            os.fsync(sink.fileno())
        if row["kind"] != "directory":
            if row["kind"] != "symlink":
                os.chmod(path, int(row["mode"], 8), follow_symlinks=False)
            os.utime(path, ns=(row["mtime_ns"], row["mtime_ns"]), follow_symlinks=False)
            current = path.lstat()
            need(current.st_uid == row["uid"] and current.st_gid == row["gid"]
                 and stat.S_IMODE(current.st_mode) == int(row["mode"], 8)
                 and current.st_mtime_ns == row["mtime_ns"],
                 "restored current owner, full mode and exact mtime agree with the original metadata")
        return None
    parse_tar(archive, manifest, members, visit)
    for path, row in reversed(directories):
        os.chmod(path, int(row["mode"], 8), follow_symlinks=False)
        os.utime(path, ns=(row["mtime_ns"], row["mtime_ns"]), follow_symlinks=False)
        actual = path.lstat()
        need(actual.st_uid == row["uid"] and actual.st_gid == row["gid"]
             and stat.S_IMODE(actual.st_mode) == int(row["mode"], 8)
             and actual.st_mtime_ns == row["mtime_ns"],
             "all original directory metadata restored after their children")
    files = {}
    for name, row in members.items():
        path = contained_path(name, roots)
        if row["kind"] == "file":
            fact = digest_file(path, physical=True)
            need(fact["bytes"] == row["size"] and fact["sha256"] == row["sha256"]
                 and fact["mode"] == int(row["mode"], 8) and fact["mtime_ns"] == row["mtime_ns"],
                 "all restored current complete file bytes and modes reread independently")
            if "hardlink_to" in row:
                target = contained_path(row["hardlink_to"], roots)
                need(os.path.samefile(path, target), "every original hardlink relation preserved")
            files[str(path)] = fact
        elif row["kind"] == "symlink":
            need(path.is_symlink() and os.readlink(path) == row["target"],
                 "all original link targets remain unchanged after restoration")
    return files, existing


def select(archive, manifest, members, output, requested):
    need(requested and len(set(requested)) == len(requested) and set(requested) <= set(members),
         "every explicitly requested pure-inspection member exists exactly once")
    for name in requested:
        row = members[name]
        need(row["kind"] == "file" and "hardlink_to" not in row,
             "selected pure evidence is an ordinary complete file, never an indirect target")
    selected = {}
    def visit(event, row, sink):
        name = row["path"]
        if name not in requested:
            return None
        path = output / "selected" / name
        if event == "begin":
            path.parent.mkdir(parents=True, exist_ok=True)
            return path.open("xb")
        sink.flush()
        os.fsync(sink.fileno())
        selected[name] = dict(path=str(path), bytes=row["size"], sha256=row["sha256"],
                              original_mode=int(row["mode"], 8))
        return None
    parse_tar(archive, manifest, members, visit)
    need(set(selected) == set(requested), "every complete selected pure-inspection payload retained")
    return selected


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized asserted Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("zip", "metadata", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("artifact-id", "run-id"):
        parser.add_argument("--" + name, type=int, required=True)
    for name in ("artifact-name", "head-sha", "artifact-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--purpose", choices=sorted(PURPOSES), required=True)
    parser.add_argument("--select", action="append", default=[])
    args = parser.parse_args()
    need(args.artifact_id > 0 and args.run_id > 0
         and len(args.head_sha) == 40 and len(args.artifact_sha256) == 64
         and all(c in "0123456789abcdef" for c in args.head_sha + args.artifact_sha256)
         and args.artifact_name and "/" not in args.artifact_name,
         "exact complete artifact, run and commit identities")
    need(os.environ["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and os.environ["GITHUB_SHA"] == args.head_sha
         and int(os.environ["GITHUB_RUN_ID"]) == args.run_id,
         "only artifacts produced by other jobs of this exact current workflow run")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists()
         and not output.is_symlink(), "fresh canonical transport evidence directory")
    args.zip = args.zip.resolve(strict=True)
    args.metadata = args.metadata.resolve(strict=True)
    original_zip = args.zip.lstat()
    need(stat.S_ISREG(original_zip.st_mode) and 0 < original_zip.st_size <= MAX_ZIP,
         "bounded whole downloaded ordinary artifact ZIP")
    metadata_raw = args.metadata.read_bytes()
    metadata = json.loads(metadata_raw)
    need(metadata["id"] == args.artifact_id and metadata["name"] == args.artifact_name
         and metadata["size_in_bytes"] == original_zip.st_size
         and metadata["digest"] == "sha256:" + args.artifact_sha256 and not metadata["expired"]
         and metadata["workflow_run"]["id"] == args.run_id
         and metadata["workflow_run"]["head_sha"] == args.head_sha,
         "official complete artifact metadata agrees with exact upstream workflow outputs")
    zip_identity = digest_file(args.zip)
    need(zip_identity == dict(bytes=metadata["size_in_bytes"], sha256=args.artifact_sha256),
         "every downloaded artifact ZIP byte matches both official metadata and producer output")
    output.mkdir(parents=True)
    inventory, payloads = {}, {}
    with zipfile.ZipFile(args.zip) as archive:
        entries = archive.infolist()
        need(len(entries) == len(ZIP_MEMBERS) and {entry.filename for entry in entries} == ZIP_MEMBERS,
             "only the complete original TAR, manifest, checksums and native readback files")
        for entry in entries:
            normalized(entry.filename)
            mode = (entry.external_attr >> 16) & 0xffff
            need(not entry.is_dir() and not stat.S_ISLNK(mode) and not entry.flag_bits & 1,
                 "ordinary unencrypted artifact member data")
            bound = MAX_TAR if entry.filename == "native-evidence.tar" else MAX_MANIFEST
            need(0 < entry.file_size <= bound, "bounded complete artifact member extent")
            inventory[entry.filename] = dict(bytes=entry.file_size,
                compressed_bytes=entry.compress_size, CRC=entry.CRC, mode=mode)
            if entry.filename != "native-evidence.tar":
                with archive.open(entry) as stream:
                    raw = stream.read(bound + 1)
                    need(len(raw) == entry.file_size and stream.read(1) == b"",
                         "each complete metadata member read through ZIP CRC/EOF")
                payloads[entry.filename] = raw
                inventory[entry.filename]["sha256"] = hashlib.sha256(raw).hexdigest()
        manifest_raw = payloads["manifest.json"]
        manifest = json.loads(manifest_raw)
        need(manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["size"] == inventory["native-evidence.tar"]["bytes"],
             "the original manifest names the complete exact TAR extent")
        expected_checksums = (manifest["archive"]["sha256"] + "  native-evidence.tar\n"
            + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii")
        need(payloads["SHA256SUMS"] == expected_checksums,
             "whole original checksum file binds every TAR and manifest byte")
        roots, members = roots_and_members(manifest, args.purpose)
        for name in members:
            target = Path(roots[normalized(name).parts[0]]).joinpath(*normalized(name).parts[1:])
            need(not output.is_relative_to(target) and not target.is_relative_to(output),
                 "transport output never overlaps an original restored evidence subtree")
        whole_tar = parse_tar(archive, manifest, members)
        inventory["native-evidence.tar"]["sha256"] = whole_tar["sha256"]
        current_files, existing, selected = {}, [], {}
        if args.purpose == "join-pure-readback":
            selected = select(archive, manifest, members, output, args.select)
        else:
            need(args.select == [], "full restoration never filters any original archive member")
            current_files, existing = restore(archive, manifest, roots, members)
        need(stable_fields(args.zip.lstat()) == stable_fields(original_zip)
             and args.metadata.read_bytes() == metadata_raw,
             "complete downloaded artifact and official metadata unchanged throughout all passes")
    for name, raw in payloads.items():
        with (output / name).open("xb") as stream:
            stream.write(raw)
    with (output / "official-artifact.json").open("xb") as stream:
        stream.write(metadata_raw)
    restored = args.purpose != "join-pure-readback"
    report = dict(
        schema=("heptatorch.typed3104.session-groups.restoration.v1" if restored else
                "heptatorch.typed3104.session-groups.archive-inspection.v1"),
        status=("PASS_COMPLETE_TYPED3104_SESSION_GROUP_EVIDENCE_RESTORED" if restored else
                "PASS_COMPLETE_TYPED3104_SESSION_GROUP_ARCHIVE_PURE_INSPECTION"),
        purpose=args.purpose, source_roots=roots,
        producer=dict(repository=os.environ["GITHUB_REPOSITORY"], run_id=args.run_id,
            head_sha=args.head_sha, artifact_id=args.artifact_id, artifact_name=args.artifact_name),
        complete_artifact=zip_identity, official_artifact_metadata=identity(metadata_raw),
        complete_archive=whole_tar, complete_manifest=identity(manifest_raw),
        complete_zip_member_inventory=inventory, complete_original_member_inventory=members,
        original_native_member_readback=identity(payloads["native-member-readback.json"]),
        original_requested_inputs=manifest["requested_inputs"],
        original_missing_inputs=manifest["missing_inputs"],
        complete_member_count=len(members),
        current_restored_files=current_files, existing_identical_files_preserved=existing,
        complete_selected_pure_payloads=selected,
        every_archive_member_verified=True, whole_zip_and_tar_identity_verified=True,
        all_file_bytes_modes_and_link_targets_preserved=restored,
        all_original_absolute_roots_preserved=restored,
        historical_physical_inodes_not_relabelled_as_restored=True,
        current_physical_population_recorded_separately=restored,
        original_native_numerical_verdict_not_replaced_by_transport=True,
        native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    dump(output / "restoration.json", report)
    print(json.dumps({key: report[key] for key in (
        "schema", "status", "purpose", "producer", "complete_artifact", "complete_archive",
        "complete_manifest", "complete_member_count", "native_executed", "actual_Torch_executed")},
        sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
