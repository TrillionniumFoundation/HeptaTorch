#!/usr/bin/env python3
"""Expose the existing rank-N native F16/BF16 leaf constructor in both clients."""
import argparse, hashlib, json, os, stat
from pathlib import Path, PurePosixPath

GROUPS = (("source82", "source82", 82), ("client14", "client14", 14), ("canonical_client14", "canonical-client14", 14))
PINS = {"client14": (6557, "4782f0d6249d61bfdcf9c768aecc5b28098dd85a1c945fd75bf979d17e3c7c1f"), "canonical_client14": (6302, "92ddedef0348188e7f36c22d0c2c0900a5868441b87bc2eb3bf817b3373b96eb")}
NAME = "heptatorch/_rankn.py"
BEFORE = b"    if requires_grad and dtype.value not in (0, 4):\n"
AFTER = b"    if requires_grad and dtype.value not in (0, 4, 5, 6):\n"

def need(value, message):
    if not value: raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def read(path, expected=None):
    path = Path(path).absolute()
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symbolic input")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "regular file required")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    need(all(getattr(before, k) == getattr(after, k) for k in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")), "changed input")
    if expected is not None: need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}, "input identity: " + str(path))
    return raw

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream: stream.write(raw)
    need(read(path) == raw, "output readback")
    return dict(path=str(path), **pin(raw))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base-assembly", "base-index", "output"): parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    base, index_path, output = (p.absolute() for p in (args.base_assembly, args.base_index, args.output))
    need(base.is_dir() and not output.exists() and output != base and base not in output.parents and output not in base.parents, "fresh separate output required")
    need(not any(p.is_symlink() for p in (output, *output.parents)), "symbolic output")
    index_raw = read(index_path)
    old = json.loads(index_raw, object_pairs_hook=unique)
    contents = {}
    for group, directory, count in GROUPS:
        root = base / directory
        need(len(old[group]) == count, "complete group required")
        need(not any(p.is_symlink() for p in root.rglob("*")), "symbolic tree")
        need({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} == set(old[group]), "tree membership")
        for name, expected in old[group].items():
            rel = PurePosixPath(name)
            need(name and str(rel) == name and not rel.is_absolute() and ".." not in rel.parts and "\\" not in name, "relative name")
            contents[group, name] = read(root / name, expected)
    for group, (length, digest) in PINS.items():
        raw = contents[group, NAME]
        need(pin(raw) == dict(bytes=length, sha256=digest) and raw.count(BEFORE) == 1, "fixed client preimage")
    output.mkdir(parents=True)
    new = {k: v for k, v in old.items() if k not in {g for g, _, _ in GROUPS}}
    changes = []
    for group, directory, _ in GROUPS:
        new[group] = {}
        for name in sorted(old[group]):
            before = after = contents[group, name]
            if group in PINS and name == NAME:
                after = before.replace(BEFORE, AFTER, 1)
                need(after.count(AFTER) == 1 and after.replace(AFTER, BEFORE, 1) == before, "full client inverse")
                compile(after, directory + "/" + name, "exec")
                changes.append(dict(group=group, name=name, before=pin(before), after=pin(after), before_fragment=BEFORE.decode(), after_fragment=AFTER.decode()))
            new[group][name] = put(output / "candidate" / directory / name, after)
    need(len(changes) == 2, "two changes required")
    new.update(schema="heptatorch.highrank-half-entry.index.v1", status="CLIENT_TRANSFORM_ONLY", actual_native=None, actual_cold=None, actual_source="unchanged HIA; two client guards", parent_index=dict(path=str(index_path), **pin(index_raw)))
    result = put(output / "STATIC_SOURCE_INDEX.json", encode(new))
    report = dict(schema="heptatorch.highrank-half-entry.v1", status="PASS_TWO_CLIENT_TRANSFORMS_ONLY", source_index=result, assembly=str(output / "candidate"), changes=changes, unchanged_source_files=82, unchanged_client_files=26, native_executed=False, compiler_executed=False, full_PyTorch_qualified=False)
    for group, directory, _ in GROUPS:
        for name, expected in old[group].items(): read(base / directory / name, expected)
    read(index_path, pin(index_raw))
    put(output / "REPORT.json", encode(report))
    print(json.dumps(report, sort_keys=True))

if __name__ == "__main__": main()
