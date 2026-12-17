#!/usr/bin/env python3
"""Read the complete evidence tar once and compare selected native payloads with originals."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ARCHIVER_SHA = "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def state(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_nlink,
            info.st_mtime_ns, info.st_ctime_ns)


def ordinary(path):
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "ordinary singly linked evidence input")
    return info


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def relative(raw):
    value = PurePosixPath(raw)
    need(raw and str(value) == raw and not value.is_absolute()
         and all(part not in (".", "..", "") for part in value.parts), "normalized archive member name")
    return value


class Digest:
    def __init__(self, stream):
        self.stream = stream
        self.size = 0
        self.sha = hashlib.sha256()

    def read(self, count=-1):
        raw = self.stream.read(count)
        self.size += len(raw)
        self.sha.update(raw)
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--root", action="append", required=True, metavar="LABEL=PATH")
    parser.add_argument("--member", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "archive custody assertions enabled")
    producer = ROOT / "tools/archive_evidence.py"
    producer_raw = producer.read_bytes()
    need(identity(producer_raw)["sha256"] == ARCHIVER_SHA, "complete fixed mode-preserving archive producer")
    bundle = args.bundle.resolve(strict=True)
    manifest_path, archive_path = bundle / "manifest.json", bundle / "native-evidence.tar"
    manifest_state = ordinary(manifest_path)
    manifest_raw = manifest_path.read_bytes()
    need(state(manifest_path.lstat()) == state(manifest_state), "stable complete archive manifest")
    manifest = json.loads(manifest_raw)
    roots = {}
    for raw in args.root:
        label, separator, path = raw.partition("=")
        need(separator and path and label not in roots and relative(label).parts == (label,),
             "distinct exact original source roots")
        roots[label] = str(Path(path).resolve(strict=True))
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only" and manifest["source_roots"] == roots,
         "exact complete generic archive profile and independently supplied original roots")
    rows = {row["path"]: row for row in manifest["members"]}
    need(len(rows) == len(manifest["members"]), "unique complete manifest member population")
    selected = {}
    missing = []
    need(len(args.member) == len(set(args.member)), "unique selected complete native binaries")
    for name in args.member:
        parts = relative(name).parts
        need(parts[0] in roots and len(parts) > 1, "selected native member belongs to an original source root")
        original = Path(roots[parts[0]]).joinpath(*parts[1:])
        cursor = Path(roots[parts[0]])
        for part in parts[1:-1]:
            cursor /= part
            need(not cursor.is_symlink(), "original native path traverses no symlink")
        if name not in rows:
            need(not original.exists() and not original.is_symlink(),
                 "an existing selected native binary was omitted from the archive")
            missing.append(name)
            continue
        need(rows[name]["kind"] == "file" and "hardlink_to" not in rows[name],
             "complete independent native binary stored as an ordinary member")
        selected[name] = (original, ordinary(original))

    archive_state = ordinary(archive_path)
    seen, payloads, binaries = set(), {}, {}
    with archive_path.open("rb") as raw:
        need(state(os.fstat(raw.fileno())) == state(archive_state), "stable opened entire archive")
        digest = Digest(raw)
        with tarfile.open(fileobj=digest, mode="r|", bufsize=1 << 20) as archive:
            for member in archive:
                name = member.name
                relative(name)
                need(name in rows and name not in seen, "one exact declared archive member")
                seen.add(name)
                row = rows[name]
                need(member.mode == int(row["mode"], 8), "every archived POSIX permission mode preserved")
                if row["kind"] == "directory":
                    need(member.isdir(), "complete declared directory member")
                    continue
                if row["kind"] == "symlink":
                    need(member.issym() and member.linkname == row["target"]
                         and hashlib.sha256(os.fsencode(member.linkname)).hexdigest() == row["target_sha256"],
                         "entire preserved link target")
                    continue
                need(row["kind"] == "file", "only complete declared regular-file payloads")
                if "hardlink_to" in row:
                    target = row["hardlink_to"]
                    need(member.islnk() and member.linkname == target and target in payloads
                         and payloads[target] == dict(bytes=row["size"], sha256=row["sha256"]),
                         "complete original hardlink target and identical payload identity")
                    payloads[name] = payloads[target]
                    continue
                need(member.isfile() and member.size == row["size"], "entire ordinary file payload extent")
                stream = archive.extractfile(member)
                need(stream is not None, "read complete member payload without extraction")
                original_stream = None
                if name in selected:
                    original, before = selected[name]
                    need(stat.S_IMODE(before.st_mode) == member.mode and before.st_size == member.size,
                         "selected native binary preserves original extent and execution permissions")
                    descriptor = os.open(original, os.O_RDONLY | os.O_NOFOLLOW)
                    original_stream = os.fdopen(descriptor, "rb")
                    need(state(os.fstat(original_stream.fileno())) == state(before),
                         "stable original binary before sequential byte comparison")
                observed, size = hashlib.sha256(), 0
                try:
                    while block := stream.read(1 << 20):
                        observed.update(block)
                        size += len(block)
                        if original_stream is not None:
                            need(original_stream.read(len(block)) == block,
                                 "every archived native byte equals its original in the same sequential readback pass")
                    if original_stream is not None:
                        original, before = selected[name]
                        need(original_stream.read(1) == b""
                             and state(os.fstat(original_stream.fileno())) == state(before)
                             and state(original.lstat()) == state(before),
                             "complete original binary EOF and unchanged physical state")
                finally:
                    stream.close()
                    if original_stream is not None:
                        original_stream.close()
                fact = dict(bytes=size, sha256=observed.hexdigest())
                need(fact == dict(bytes=row["size"], sha256=row["sha256"]),
                     "entire actual archive payload independently hashed during readback")
                payloads[name] = fact
                if name in selected:
                    binaries[name] = dict(original_path=str(selected[name][0]),
                        archived=fact, original=fact, mode=member.mode,
                        every_byte_equal=True, original_EOF=True,
                        original_physical_state_unchanged=True)
        # Include the tar end markers and trailing record padding in the same
        # archive digest; no second archive pass or member payload reread occurs.
        while digest.read(1 << 20):
            pass
        need(state(os.fstat(raw.fileno())) == state(archive_state), "archive unchanged through complete sequential read")
        observed_archive = dict(bytes=digest.size, sha256=digest.sha.hexdigest())
    need(seen == set(rows) and set(binaries) == set(selected), "complete member and selected binary census")
    need(observed_archive == dict(bytes=manifest["archive"]["size"], sha256=manifest["archive"]["sha256"])
         and manifest["archive"]["path"] == "native-evidence.tar",
         "entire tar bytes, end markers and padding match the complete archive identity")
    need(state(archive_path.lstat()) == state(archive_state)
         and manifest_path.read_bytes() == manifest_raw
         and state(manifest_path.lstat()) == state(manifest_state),
         "entire archive and manifest remain unchanged")
    for original, before in selected.values():
        need(state(original.lstat()) == state(before), "all original native binaries unchanged after the full pass")
    need(producer.read_bytes() == producer_raw, "archive producer unchanged")
    checksums = (bundle / "SHA256SUMS").read_bytes()
    expected = (observed_archive["sha256"] + "  native-evidence.tar\n"
                + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode()
    need(checksums == expected, "entire uploaded checksum list matches both actual complete files")
    report = dict(schema="heptatorch.nested-options-logical.archive-readback.v1",
        status="PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK", qualification="transport-only",
        archive=observed_archive, manifest=identity(manifest_raw), checksums=identity(checksums),
        complete_members=len(seen), complete_file_payload_identities=len(payloads),
        selected_native_binaries=binaries, missing_selected_native_paths=missing,
        all_declared_member_payloads_and_modes_verified=True,
        selected_native_original_bytes_hashes_modes_and_extents_equal=True,
        single_sequential_archive_readback_pass=True, files_extracted=False,
        archived_producer_code_executed=False, compiler_executed=False,
        native_executed=False, actual_Torch_executed=False,
        earlier_failure_conclusions_changed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: report[key] for key in
        ("status", "archive", "complete_members", "selected_native_binaries", "missing_selected_native_paths")},
        sort_keys=True))


if __name__ == "__main__":
    main()
