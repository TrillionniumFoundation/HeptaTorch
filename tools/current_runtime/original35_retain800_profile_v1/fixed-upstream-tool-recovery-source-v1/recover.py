#!/usr/bin/env python3
"""Recover the complete fixed Hepta source without changing any tool contract."""
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback
import urllib.request

def sha(data):
    return hashlib.sha256(data).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated coordinator")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    raw_tree = (package / "upstream-tree.json").read_bytes()
    need(sha(raw_tree) == policy["tree_record_sha256"], "complete original tree record")
    tree = json.loads(raw_tree)
    need(tree["sha"] == policy["tree"] and tree["truncated"] is False, "untruncated fixed Git tree")
    expected = {row["path"]: row for row in tree["tree"] if row["type"] == "blob"}
    need(len(expected) == 2580 and sum(row["size"] for row in expected.values()) == 72216393, "complete fixed upstream population")
    need(all(row["mode"] == "100644" for row in expected.values()), "original regular file modes")
    output = package.parent / "actual-v1"
    output.mkdir()
    result = dict(schema="heptatorch.original35.fixed-upstream-recovery.v1", status="RUNNING", policy=policy,
                  native_compilation_performed=False, numerical_qualification=False)
    try:
        old_repo = Path(policy["original_repository"])
        physical = []
        for name in ("tools/compiler-profile", "tools/modules", "tools/owned_modules", "tools/owned_sessions", "tools/stack_budget", "tools/current_runtime/entropy_linker"):
            directory = old_repo / name
            members = []
            if directory.is_dir():
                for file in sorted(directory.rglob("*")):
                    if file.is_file():
                        info = file.lstat()
                        members.append(dict(path=str(file.relative_to(old_repo)), bytes=info.st_size,
                                            regular=stat.S_ISREG(info.st_mode), links=info.st_nlink))
            physical.append(dict(path=str(directory), exists=directory.exists(), files=members))
        (output / "original-repository-stage0-inventory.json").write_text(json.dumps(physical, indent=2, sort_keys=True) + "\n")
        archive = output / "upstream.tar.gz"
        request = urllib.request.Request(policy["url"], headers={"User-Agent": "HeptaTorch-fixed-source-recovery"})
        with urllib.request.urlopen(request, timeout=90) as response, archive.open("xb") as stream:
            need(response.status == 200, "full original HTTP response")
            result["transport"] = dict(url=response.url, status=response.status, headers=list(response.headers.items()))
            while True:
                block = response.read(1048576)
                if not block:
                    break
                stream.write(block)
        archive_raw = archive.read_bytes()
        result["archive"] = dict(bytes=len(archive_raw), sha256=sha(archive_raw))
        source = output / "source"
        source.mkdir()
        seen = set()
        records = []
        prefixes = set()
        with tarfile.open(archive, "r:gz") as tar:
            for member in tar:
                pure = PurePosixPath(member.name)
                need(not pure.is_absolute() and ".." not in pure.parts and pure.parts, "safe exact upstream archive path")
                prefixes.add(pure.parts[0])
                if member.isdir():
                    continue
                need(member.isfile() and not member.issym() and not member.islnk(), "regular original member")
                relative = "/".join(pure.parts[1:])
                need(relative in expected and relative not in seen, "exact complete Git inventory member")
                row = expected[relative]
                raw = tar.extractfile(member).read()
                blob = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
                need(len(raw) == row["size"] and blob == row["sha"], "complete Git blob: " + relative)
                target = source.joinpath(*PurePosixPath(relative).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(raw)
                target.chmod(0o644)
                reread = target.read_bytes()
                info = target.lstat()
                need(reread == raw and stat.S_IMODE(info.st_mode) == 0o644 and info.st_nlink == 1, "physical source reread")
                records.append(dict(path=relative, bytes=len(raw), sha256=sha(raw), git_blob=blob, mode=0o644))
                seen.add(relative)
        need(len(prefixes) == 1 and seen == set(expected), "all 2580 original source files, no omitted member")
        result.update(status="PASS_COMPLETE_FIXED_UPSTREAM_SOURCE_ONLY", source_directory=str(source),
                      files=records, file_count=len(records), file_bytes=sum(row["bytes"] for row in records))
    except BaseException:
        result.update(status="FAIL_FIXED_UPSTREAM_SOURCE_RECOVERY", error=traceback.format_exc())
        raise
    finally:
        (output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
        print(json.dumps({key: result.get(key) for key in ("status", "file_count", "file_bytes", "archive", "error")}), flush=True)

if __name__ == "__main__":
    main()
