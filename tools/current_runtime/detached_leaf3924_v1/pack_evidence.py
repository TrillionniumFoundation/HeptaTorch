"""Package named, complete observation directories without executing them."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--group", action="append", required=True,
                        help="archive directory name=complete physical directory")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    members, groups, names = [], [], set()
    elf_members = []
    inputs = []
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
                inputs.append((member, pin(raw), mode))
                if raw.startswith(b"\x7fELF"):
                    elf_members.append(name)
                count += 1
            if not count:
                raise ValueError("empty evidence group")
            groups.append({"name": label, "source": str(directory), "files": count})
    raw = stream.getvalue()
    compressed = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_SHA256, preset=1)
    encoded = base64.encodebytes(compressed)
    index = {"schema": "heptatorch.detached-leaf3924.execution-evidence.v1",
             "archive_file": "observations.tar.xz.b64", "encoded": pin(encoded),
             "compressed": pin(compressed), "tar": pin(raw),
             "groups": groups, "members": members,
             "member_count": len(members), "member_bytes": sum(item["bytes"] for item in members),
             "native_executable_embedded": bool(elf_members), "elf_members": elf_members,
             "historical_physical_identity_transferred": False}
    for path, identity, mode in inputs:
        if pin(path.read_bytes()) != identity or stat.S_IMODE(path.lstat().st_mode) != mode:
            raise RuntimeError("input changed before packaging finished: " + str(path))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / index["archive_file"]).write_bytes(encoded)
    index_raw = (json.dumps(index, sort_keys=True, indent=2) + "\n").encode()
    (args.output / "index.json").write_bytes(index_raw)
    print(json.dumps({"index": pin(index_raw), "members": len(members),
                      "member_bytes": index["member_bytes"], "archive": pin(encoded)}, sort_keys=True))


if __name__ == "__main__":
    main()
