"""Package named, complete observation directories without executing them."""
import argparse
import base64
import gzip
import hashlib
import io
import importlib.util
import sys
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError("use checked Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--group", action="append", required=True,
                        help="archive directory name=complete physical directory")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    members, groups, names, inputs = [], [], set(), {}
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w", format=tarfile.PAX_FORMAT) as archive:
        for group in args.group:
            label, separator, source = group.partition("=")
            path = PurePosixPath(label)
            if not separator or path.is_absolute() or path.parts != (label,) or label in ("", ".", ".."):
                raise ValueError("one safe group name and source directory are required")
            if label in names:
                raise ValueError("duplicate group " + label)
            names.add(label)
            directory = Path(source).resolve(strict=True)
            if not directory.is_dir():
                raise ValueError("group source must be a directory")
            count = 0
            for member in sorted(directory.rglob("*")):
                before = member.lstat()
                if stat.S_ISDIR(before.st_mode):
                    continue
                if not stat.S_ISREG(before.st_mode):
                    raise ValueError("archive accepts regular files only: " + str(member))
                raw = member.read_bytes()
                inputs[member] = pin(raw)
                after = member.lstat()
                if (before.st_dev, before.st_ino, before.st_size, before.st_mode,
                    before.st_mtime_ns, before.st_ctime_ns) != (
                        after.st_dev, after.st_ino, after.st_size, after.st_mode,
                        after.st_mtime_ns, after.st_ctime_ns):
                    raise RuntimeError("input changed while packaging")
                name = label + "/" + member.relative_to(directory).as_posix()
                mode = stat.S_IMODE(before.st_mode)
                entry = tarfile.TarInfo(name)
                entry.size, entry.mode, entry.mtime = len(raw), mode, 0
                archive.addfile(entry, io.BytesIO(raw))
                members.append({"path": name, "mode": mode, **pin(raw)})
                count += 1
            if not count:
                raise ValueError("empty evidence group")
            groups.append({"name": label, "source": str(directory), "files": count})
    raw = stream.getvalue()
    compressed = gzip.compress(raw, compresslevel=9, mtime=0)
    padding = (-len(compressed)) % 49152
    padded = compressed + b"\0" * padding
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "parts").mkdir()
    chunks = []
    for offset in range(0, len(padded), 49152):
        decoded = padded[offset:offset + 49152]
        encoded = base64.b64encode(decoded) + b"\n"
        if len(decoded) != 49152 or len(encoded) != 65537:
            raise ValueError("fixed complete transport chunk")
        name = "parts/" + str(len(chunks)).zfill(4) + ".b64"
        with (args.output / name).open("xb") as target:
            target.write(encoded)
        chunks.append(dict(path=name, decoded=pin(decoded), encoded=pin(encoded)))
    index = {"schema": "heptatorch.f64-detach-leaf.complete-evidence.v3",
             "chunk_bytes": 49152, "encoded_chunk_bytes": 65537, "chunks": chunks,
             "padded_compressed": pin(padded), "padding_bytes": padding,
             "compressed": pin(compressed), "tar": pin(raw),
             "groups": groups, "members": members,
             "member_count": len(members), "member_bytes": sum(item["bytes"] for item in members),
             "native_executable_embedded": True, "historical_physical_identity_transferred": False}
    index_raw = (json.dumps(index, sort_keys=True, indent=2) + "\n").encode()
    with (args.output / "index.json").open("xb") as target:
        target.write(index_raw)
    restore_path = Path(__file__).with_name("restore.py")
    spec = importlib.util.spec_from_file_location("complete_leaf_evidence_restore", restore_path)
    restore = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(restore)
    _, restored_index, restored_files = restore.load_bundle(args.output, pin(index_raw)["sha256"])
    if restored_index != index or len(restored_files) != len(members):
        raise ValueError("whole archive readback failed")
    for member, expected in inputs.items():
        if pin(member.read_bytes()) != expected:
            raise RuntimeError("packaging input changed")
    verification = dict(status="PASS_COMPLETE_ARCHIVE_READBACK", index=pin(index_raw),
                        members=len(members), member_bytes=index["member_bytes"],
                        compressed=pin(compressed), chunks=len(chunks), all_inputs_unchanged=True,
                        native_executable_executed=False, archived_failures_preserved=True)
    with (args.output / "archive-readback.json").open("x") as target:
        target.write(json.dumps(verification, sort_keys=True, indent=2) + "\n")
    print(json.dumps(verification, sort_keys=True))


if __name__ == "__main__":
    main()
