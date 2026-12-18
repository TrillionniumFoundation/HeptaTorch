#!/usr/bin/env python3
"""Validate both whole sources and retained complete-file admission predicates."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "tools/current_runtime/training_fma3395_int64_full35_v1"

def need(value, message):
    if not value:
        raise ValueError("complete input retention source: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def whole_inverse(basis, actual, proof):
    need(pin(basis) == proof["basis"] and pin(actual) == proof["candidate"], "complete original and successor identities")
    forward = basis
    for row in proof["edits"]:
        before, after = row["before"].encode(), row["after"].encode()
        need(row["count"] == 1 and forward.count(before) == 1 and after not in forward, "one original full context")
        forward = forward.replace(before, after, 1)
    need(forward == actual, "entire forward derivation")
    for row in reversed(proof["edits"]):
        before, after = row["before"].encode(), row["after"].encode()
        need(forward.count(after) == 1, "one full inverse context")
        forward = forward.replace(after, before, 1)
    need(forward == basis, "entire original source recovered")
    compile(actual, "<whole actual source>", "exec", dont_inherit=True, optimize=0)
    return dict(basis=pin(basis), actual=pin(actual), edits=len(proof["edits"]), entire_forward_and_inverse=True)

def load(path, raw, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result

def methods(raw):
    text = raw.decode()
    tree = ast.parse(text)
    result = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            result[node.name] = ast.get_source_segment(text, node)
        elif isinstance(node, ast.ClassDef):
            for member in node.body:
                if isinstance(member, ast.FunctionDef):
                    result[node.name + "." + member.name] = ast.get_source_segment(text, member)
    return result

def rejection(label, old_call, new_call):
    errors = []
    for call in (old_call, new_call):
        try:
            call()
        except (ValueError, FileNotFoundError) as error:
            errors.append(dict(type=type(error).__name__, text=str(error)))
        else:
            raise ValueError("original complete predicate unexpectedly accepted: " + label)
    need(errors[0] == errors[1], "same original rejection and complete diagnostic: " + label)
    return dict(label=label, original=errors[0], successor=errors[1])

def behavior(old_module, new_module, scratch):
    scratch.mkdir(parents=True, exist_ok=False)
    files = []
    for index, data in enumerate((b"", b"all original input bytes\x00\xff", bytes(range(256)) * 17)):
        path = scratch / (str(index) + ".bin")
        path.write_bytes(data)
        path.chmod(0o640)
        files.append((path, data))
    a, b = old_module.Inputs(), new_module.Inputs()
    read_counts = {}
    original_read = Path.read_bytes
    def counted(path):
        read_counts[str(path)] = read_counts.get(str(path), 0) + 1
        return original_read(path)
    Path.read_bytes = counted
    try:
        for path, data in files:
            need(a.bind(path, sha(data)) == b.bind(path, sha(data)) == data, "complete first reads")
        first_b = dict(b.values)
        for path, data in files:
            need(a.bind(path, sha(data)) == b.bind(path, sha(data)) == data, "complete repeated reads")
        a.recheck()
        b.recheck()
    finally:
        Path.read_bytes = original_read
    need(a.records == b.records and a.identities == b.identities and a.values == b.values, "complete original records, identities and bytes")
    need(all(read_counts[str(path)] == 6 for path, _ in files), "first, repeated and recheck each still perform an actual complete read")
    need(all(b.values[path] is first_b[path] for path, _ in files), "only equal immutable snapshots are retained")
    parent = new_module.Inputs()
    child = new_module.Inputs(parent.bind)
    path, data = files[1]
    need(child.bind(path) == data and child.values[path] is parent.values[path], "full parent-equal immutable bytes can be shared")
    child.recheck()
    parent.recheck()
    mutable = bytearray(data)
    mutable_parent_child = new_module.Inputs(lambda *args: mutable)
    immutable_snapshot = mutable_parent_child.bind(path)
    need(type(immutable_snapshot) is bytes and immutable_snapshot == data,
         "an equal mutable parent result cannot replace the physical immutable snapshot")
    mutable[0] ^= 1
    need(mutable_parent_child.values[path] == data,
         "later mutation of the parent result cannot change the retained snapshot")
    view = memoryview(data)
    view_parent_child = new_module.Inputs(lambda *args: view)
    need(type(view_parent_child.bind(path)) is bytes and view_parent_child.values[path] == data,
         "an equal memoryview is not retained instead of complete physical bytes")
    controls = []
    controls.append(rejection("wrong complete expected SHA", lambda: old_module.Inputs().bind(path, "0" * 64), lambda: new_module.Inputs().bind(path, "0" * 64)))
    controls.append(rejection("relative path", lambda: old_module.Inputs().bind(Path("relative.bin")), lambda: new_module.Inputs().bind(Path("relative.bin"))))
    controls.append(rejection("parent complete bytes differ", lambda: old_module.Inputs(lambda *args: b"different").bind(path), lambda: new_module.Inputs(lambda *args: b"different").bind(path)))
    symlink = scratch / "symlink.bin"
    symlink.symlink_to(path)
    controls.append(rejection("symbolic link", lambda: old_module.Inputs().bind(symlink), lambda: new_module.Inputs().bind(symlink)))
    hardlink = scratch / "hardlink.bin"
    os.link(path, hardlink)
    controls.append(rejection("multiple hard links", lambda: old_module.Inputs().bind(path), lambda: new_module.Inputs().bind(path)))
    hardlink.unlink()
    for label, mutate in (
        ("changed complete bytes", lambda p: p.write_bytes(b"modified content")),
        ("changed mode", lambda p: p.chmod(0o600)),
        ("same bytes with replaced inode", None),
    ):
        target = scratch / (label.replace(" ", "-") + ".bin")
        target.write_bytes(data)
        target.chmod(0o644)
        old, new = old_module.Inputs(), new_module.Inputs()
        need(old.bind(target) == new.bind(target) == data, "same whole pre-mutation snapshot")
        if mutate is None:
            replacement = scratch / "replacement.bin"
            replacement.write_bytes(data)
            replacement.chmod(0o644)
            replacement.replace(target)
        else:
            mutate(target)
        controls.append(rejection(label, old.recheck, new.recheck))
    return dict(complete_inputs=3, actual_reads_per_input=6, complete_records_and_identities_equal=True,
                original_snapshots_retained=True, parent_bytes_shared_after_complete_equality=True,
                rejection_controls=controls, native_executed=False, Torch_executed=False)

def check(output):
    need(__debug__ and not sys.flags.optimize, "all assertions enabled")
    need(not output.exists(), "fresh independent source report")
    output.mkdir(parents=True)
    lock_raw = (HERE / "source-lock.json").read_bytes()
    lock = json.loads(lock_raw)
    bound = {}
    for name, want in lock["files"].items():
        path = HERE / name
        before = path.lstat()
        raw = path.read_bytes()
        after = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and path.resolve() == path,
             "ordinary complete source input")
        need((before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
             == (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_mtime_ns, after.st_ctime_ns), "stable source identity")
        need(pin(raw) == {k:want[k] for k in ("bytes", "sha256")}, "complete source pin " + name)
        bound[name] = raw
    for name in ("profile.py", "prepare_execution.py"):
        need((OLD / name).read_bytes() == bound["basis-" + name], "original physical source remains whole and unchanged")
    inverses = {}
    for name, ledger in (("profile.py", "profile-inverse.json"), ("prepare_execution.py", "prepare-inverse.json")):
        inverses[name] = whole_inverse(bound["basis-" + name], bound[name], json.loads(bound[ledger]))
    before, after = methods(bound["basis-profile.py"]), methods(bound["profile.py"])
    need(before.keys() == after.keys(), "all complete original profile methods retained")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["Inputs.bind"] and before["Inputs.recheck"] == after["Inputs.recheck"],
         "only the declared input retention body changes; original full recheck unchanged")
    old = load(HERE / "basis-profile.py", bound["basis-profile.py"], "retention_original_full_profile")
    new = load(HERE / "profile.py", bound["profile.py"], "retention_successor_full_profile")
    observed = behavior(old, new, output / "behavior-fixtures")
    for name, raw in bound.items():
        need((HERE / name).read_bytes() == raw, "all complete new sources unchanged after source checks")
    report = dict(schema="heptatorch.original206.complete-input-retention-source.v1",
                  status="PASS_WHOLE_INVERSES_AND_ORIGINAL_INPUT_PREDICATES_ONLY", inverses=inverses,
                  changed_profile_methods=changed, unchanged_profile_methods=len(before)-len(changed),
                  actual_behavior=observed, source_lock=pin(lock_raw), sources={name:pin(raw) for name,raw in bound.items()},
                  resource_limits_modified=False, source_or_numerical_predicates_removed=False,
                  original33_executed=False, original35_qualified=False, native_executed=False, Torch_executed=False)
    (output / "report.json").write_bytes(encoded(report))
    print(json.dumps({"status":report["status"], "complete_sources":len(bound), "negative_controls":len(observed["rejection_controls"])}))
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    check(parser.parse_args().output.absolute())
