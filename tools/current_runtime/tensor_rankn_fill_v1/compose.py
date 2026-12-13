#!/usr/bin/env python3
"""Inactive, text-only composition of the complete rank-N fill163 candidate.

This module neither parses/interprets HIA nor compiles or runs a candidate.
No network, Torch, subprocess or reference-result imports are used.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

PARENT_SHA256 = "9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1"
PARENT_BYTES = 4873464
CANDIDATE_SHA256 = "69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c"
CANDIDATE_BYTES = 4886611
ADDED = (
    "rankn_fill_previous_command", "rankn_fill_emit_response",
    "rankn_fill_admit", "rankn_fill_address", "rankn_fill_tensor",
    "rankn_fill_command",
)
FUNCTION = re.compile(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n", re.M)

def need(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob_sha1": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
    }

def read_regular(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need((opened.st_dev, opened.st_ino) == (before.st_dev, before.st_ino), "input replaced before open")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(tuple(getattr(opened, x) for x in fields) == tuple(getattr(after, x) for x in fields), "input changed while read")
    need(len(raw) == after.st_size, "short input")
    return raw

def bodies(raw):
    text = raw.decode("utf-8", "strict")
    matches = list(FUNCTION.finditer(text))
    need(matches, "no complete functions")
    names = [m.group(1) for m in matches]
    need(len(names) == len(set(names)), "duplicate function")
    return names, {m.group(1): m.group(0).encode("utf-8") for m in matches}

def replace_once(raw, old, new):
    need(raw.count(old) == 1, "whole body not unique")
    return raw.replace(old, new, 1)

def compose(parent_path, source_root):
    root = Path(source_root)
    parent = read_regular(parent_path)
    need(len(parent) == PARENT_BYTES and pin(parent)["sha256"] == PARENT_SHA256, "wrong complete parent")
    scope = json.loads(read_regular(root / "scope.json"))
    need(scope["status"] == "INACTIVE_STATIC_SOURCE_ONLY", "scope label")
    before = read_regular(root / "before/command.hepta")
    after = read_regular(root / "after/command.hepta")
    added = [read_regular(root / ("added/" + name + ".hepta")) for name in ADDED]
    expected = json.loads(read_regular(root / "static-report.json"))
    need(pin(parent) == {k: expected["parent"][k] for k in ("bytes", "sha256", "git_blob_sha1")}, "parent report binding")
    candidate = replace_once(parent, before, after) + b"".join(added)
    need(len(candidate) == CANDIDATE_BYTES and pin(candidate)["sha256"] == CANDIDATE_SHA256, "candidate aggregate")
    restored = replace_once(candidate[:-sum(map(len, added))], after, before)
    need(restored == parent, "whole parent inverse")
    old_order, old_bodies = bodies(parent)
    new_order, new_bodies = bodies(candidate)
    need(len(old_order) == 1487 and len(new_order) == 1493, "function census")
    need(new_order == old_order + list(ADDED), "function order")
    need(old_bodies["command"] == before and new_bodies["command"] == after, "dispatcher endpoints")
    for name in old_order:
        if name != "command":
            need(new_bodies[name] == old_bodies[name], "changed old body: " + name)
    for name, raw in zip(ADDED, added):
        need(new_bodies[name] == raw, "added body mismatch")
    modules = json.loads(read_regular(root / "complete-body-derivations.json"))["modules"]
    for module in modules:
        original = module["before"]["text"].encode("utf-8")
        value = original
        for edit in module["edits"]:
            value = replace_once(value, edit["before"].encode("utf-8"), edit["after"].encode("utf-8"))
        need(value == module["after"]["text"].encode("utf-8"), "full forward inverse")
        for edit in reversed(module["edits"]):
            value = replace_once(value, edit["after"].encode("utf-8"), edit["before"].encode("utf-8"))
        need(value == original, "full reverse inverse")
        need(pin(original) == {k: module["before"][k] for k in ("bytes", "sha256", "git_blob_sha1")}, "inverse source pin")
    need(old_bodies["typed_fill"] == read_regular(root / "origins/typed_fill.hepta"), "old fill changed")
    need(old_bodies["entry"] == new_bodies["entry"], "public entry changed")
    return candidate, {
        "schema": "heptatorch.rankn-fill163.text-composition-output.v1",
        "status": "TEXT_COMPOSITION_ONLY_NO_QUALIFICATION",
        "parent": pin(parent), "candidate": pin(candidate),
        "functions": 1493, "unchanged_parent_noncommand_bodies": 1486,
        "old_typed_fill_unchanged": True, "public_entry_unchanged": True,
        "fixed_parser_run": False, "native_run": False, "oracle_run": False,
    }

def write_new(path, raw, mode):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    os.chmod(path, mode)
    need(read_regular(path) == raw, "output readback mismatch")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent", required=True)
    parser.add_argument("--source-root", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    candidate, report = compose(args.parent, args.source_root)
    output = Path(args.output)
    output.mkdir(mode=0o700, parents=False, exist_ok=False)
    write_new(output / "aggregate.hepta", candidate, 0o644)
    write_new(output / "text-composition-report.json", (json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8"), 0o600)
    print(json.dumps(report, sort_keys=True))

if __name__ == "__main__":
    main()
