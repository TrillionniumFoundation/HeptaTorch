#!/usr/bin/env python3
"""Expose the existing checked rank-N half leaf constructor in both clients.

All tensor allocation, leaf admission and arithmetic remain native HIA.
This overlay changes only the two matching _rankn.py transport modules.
It does not confer cast/backward qualification on a source or executable.
"""
import argparse
import hashlib
import json
from pathlib import Path

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def transform(raw):
    text = raw.decode("utf-8")
    edits = (
        ("    if requires_grad and dtype.value not in (0, 4):\n",
         "    if requires_grad and dtype.value not in (0, 4, 5, 6):\n"),
        ("    if requires_grad:\n        commands.append((90, reference(1), 1))\n",
         "    if requires_grad:\n"
         "        # Opcode 202 admits a native rank-N leaf after checking its\n"
         "        # complete descriptor, Storage, Version and geometry owner.\n"
         "        command = ((202, 1, 1, reference(1)) if dtype.value in (5, 6)\n"
         "                   else (90, reference(1), 1))\n"
         "        commands.append(command)\n"),
    )
    for before, after in edits:
        if text.count(before) != 1:
            raise ValueError("rank-N constructor preimage does not match")
        text = text.replace(before, after, 1)
    after = text.encode("utf-8")
    compile(after, "_rankn.py", "exec")
    for before, change in reversed(edits):
        if text.count(change) != 1:
            raise ValueError("rank-N constructor inverse is ambiguous")
        text = text.replace(change, before, 1)
    if text.encode("utf-8") != raw:
        raise ValueError("rank-N constructor inverse does not restore input")
    return after

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base = args.base_assembly.resolve(strict=True)
    out = args.output.absolute()
    if out.exists() or base == out or base in out.parents or out in base.parents:
        raise ValueError("output must be a fresh separate directory")
    groups = ("source82", "client14", "canonical-client14")
    source = {}
    for group in groups:
        root = base / group
        if not root.is_dir():
            raise ValueError("missing complete assembly group: " + group)
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError("symlink assembly input")
            if path.is_file():
                source[str(path.relative_to(base))] = path.read_bytes()
    expected = {"source82": 82, "client14": 14, "canonical-client14": 14}
    if {g: sum(n.startswith(g + "/") for n in source) for g in groups} != expected:
        raise ValueError("complete 110-file assembly required")
    changed = {}
    for group in groups[1:]:
        name = group + "/heptatorch/_rankn.py"
        changed[name] = transform(source[name])
    out.mkdir(parents=True)
    for name, before in source.items():
        dest = out / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(changed.get(name, before))
    index = {name: {"before": identity(raw), "after": identity((out / name).read_bytes())}
             for name, raw in source.items()}
    actual_changes = sorted(n for n, row in index.items() if row["before"] != row["after"])
    if actual_changes != sorted(changed):
        raise ValueError("unexpected assembly mutation")
    report = {"schema": "heptatorch.highrank-half-constructor-client.r50.v1",
              "base_assembly": str(base), "assembly": str(out),
              "changed_files": actual_changes,
              "source82_unchanged": True, "unchanged_client_files": 26,
              "native_executed": False, "files": index}
    (out / "CLIENT_OVERLAY.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("schema", "assembly", "changed_files", "native_executed")}, sort_keys=True))

if __name__ == "__main__":
    main()

