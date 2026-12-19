#!/usr/bin/env python3
"""Recover unchanged, complete original compiler/module/session recipes."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import urllib.request

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def physical(path):
    st = path.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "ordinary single file")
    return [st.st_dev, st.st_ino, st.st_size, st.st_mode, st.st_mtime_ns, st.st_ctime_ns, st.st_nlink]

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated recovery")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    raw_catalog = (package / "catalog.json").read_bytes()
    need(sha(raw_catalog) == policy["catalog_sha256"], "whole original Git catalog")
    catalog = json.loads(raw_catalog)
    need(len(catalog) == 67 and sum(row["size"] for row in catalog) == 436775, "complete four original packages")
    output = package.parent / "actual-v1"
    output.mkdir()
    repository = output / "repository"
    repository.mkdir()
    old = Path(policy["original_repository"]).resolve(strict=True)
    records = []
    def fetch(row):
        relative = PurePosixPath(row["path"])
        need(not relative.is_absolute() and ".." not in relative.parts, "fixed relative Git path")
        url = policy["raw_prefix"] + row["path"]
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"HeptaTorch-fixed-tool-recipe-recovery"}), timeout=90) as response:
            need(response.status == 200, "complete original Git HTTP response")
            raw = response.read()
        need(len(raw) == row["size"] and blob(raw) == row["sha"], "exact original Git blob: " + row["path"])
        mode = int(row["mode"], 8) & 0o777
        path = repository.joinpath(*relative.parts)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(mode)
        need(path.read_bytes() == raw and stat.S_IMODE(path.stat().st_mode) == mode, "full recipe byte/mode reread")
        original = old.joinpath(*relative.parts)
        original_identical = None
        if original.is_file():
            before = physical(original)
            original_identical = original.read_bytes() == raw
            need(original_identical and physical(original) == before, "unchanged existing original input")
        return dict(path=row["path"], bytes=len(raw), sha256=sha(raw), git_blob=blob(raw), mode=mode,
                    existing_original_identical=original_identical)
    with ThreadPoolExecutor(max_workers=4) as pool:
        records.extend(pool.map(fetch, catalog))
    for directory in ("tools/stack_budget", "tools/current_runtime/entropy_linker"):
        source = old / directory
        need(source.is_dir(), "whole original package present")
        for path in sorted(source.rglob("*")):
            if path.is_dir():
                continue
            before = physical(path)
            raw = path.read_bytes()
            need(physical(path) == before, "stable entire original package member")
            relative = path.relative_to(old)
            target = repository / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            mode = stat.S_IMODE(before[3])
            target.chmod(mode)
            need(target.read_bytes() == raw and stat.S_IMODE(target.stat().st_mode) == mode, "original package exact independent copy")
            records.append(dict(path=relative.as_posix(), bytes=len(raw), sha256=sha(raw), git_blob=blob(raw), mode=mode,
                                original_path=str(path), original_identity=before))
    report = dict(schema="heptatorch.original35.complete-original-tool-recipes.v1",
                  status="PASS_COMPLETE_FIXED_RECIPES_AND_ORIGINAL_INPUTS_ONLY",
                  original_repository_commit=policy["commit"], repository=str(repository), files=records,
                  file_count=len(records), file_bytes=sum(row["bytes"] for row in records),
                  native_compilation_performed=False, numerical_qualification=False,
                  original_native_tool_pins_changed=False)
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key:report[key] for key in ("status","file_count","file_bytes","repository")}), flush=True)

if __name__ == "__main__":
    main()
