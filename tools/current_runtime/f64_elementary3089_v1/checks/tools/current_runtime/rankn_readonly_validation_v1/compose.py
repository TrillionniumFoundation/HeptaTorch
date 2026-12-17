#!/usr/bin/env python3
"""Remove an error-writing accessor from private strided validation."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d"
READER = HERE.parent / "f64_rounding_nan_v1/compose.py"
READER_SHA = "9f6b0c73750d1b2e7ce3e3c230ef79a3d6cc8f7676086ff3a0648fdc37acb7ec"
CONTRACT = ROOT / "tests/common2019_original35_v1/source-contract.json"
CONTRACT_SHA = "1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"
TARGETS = ("strided60015_view_valid", "stridedchain2409_root_view_valid")
OLD = (b'  av310:u64 = call(av265,av266) {"function":"tversion"}\n'
       b'  av311:bool = compare.le(av309,av310)\n')
NEW = b'  av311:bool = call(av265,av266,av309) {"function":"rankn_readonly_version_at_least"}\n'


def utility():
    raw = READER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != READER_SHA:
        raise ValueError("exact shared stable-file reader required")
    spec = importlib.util.spec_from_file_location("readonly_stable_source", READER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.need(READER.read_bytes() == raw, "source reader remains unchanged")
    return module


def readonly_closures(bodies, contract, u):
    result = {}
    for root, expected in contract["readonly_closures"].items():
        pending, seen, operations = [root], set(), set()
        while pending:
            name = pending.pop()
            if name in seen:
                continue
            u.need(name in bodies, "every read-only callee is present")
            seen.add(name)
            body = bodies[name]
            typed = {v.decode() for v in re.findall(
                rb"^\s+[A-Za-z_0-9]+:[A-Za-z_0-9]+ = ([A-Za-z_.0-9]+)\(", body, re.M)}
            complete = {v.decode() for v in re.findall(
                rb"^\s+[A-Za-z_0-9]+(?::[A-Za-z_0-9]+)? = ([A-Za-z_.0-9]+)\(", body, re.M)}
            u.need(complete == typed and complete <= set(expected["opcodes"])
                   and not any(word in op for op in complete for word in ("store", "alloc", "fill", "copy")),
                   "unchanged original read-only instruction allowlist: " + name)
            operations.update(typed)
            pending.extend(v.decode() for v in re.findall(rb'"function":"([^"]+)"', body))
        result[root] = dict(functions=len(seen), names=sorted(seen), opcodes=sorted(operations))
    return result


def compose(parent_path, expected_parent_sha256=PARENT):
    u = utility()
    u.need(isinstance(expected_parent_sha256, str)
           and re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256), "explicit complete parent SHA-256")
    parent = u.read(parent_path, expected_parent_sha256)
    lock_raw = u.read(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    kernels = u.read(HERE / "kernels.hepta", lock["kernels_sha256"])
    contract_raw = u.read(CONTRACT, CONTRACT_SHA)
    before = u.functions(parent)
    additions = u.functions(kernels)
    u.need(set(additions) == {"rankn_readonly_version_at_least"}, "one isolated read-only helper")
    u.need(not set(additions) & set(before), "repair helper is new")
    for name, expected in lock["dependencies"].items():
        u.need(name in before and u.sha(before[name]) == expected, "complete unchanged read dependency: " + name)
    source, aliases, replacements = parent, [], {}
    for name in TARGETS:
        old = before[name]
        u.need(u.sha(old) == lock["changed_parent_functions"][name], "exact inherited validator: " + name)
        alias = "readonly_previous_" + name
        u.need(alias not in before and old.count(OLD) == 1 and NEW not in old,
               "one exact Version comparison replacement")
        new = old.replace(OLD, NEW, 1)
        aliases.append(old.replace(("fn " + name + "(").encode(), ("fn " + alias + "(").encode(), 1))
        source = source.replace(old, new, 1)
        replacements[name] = new
    tail = b"".join(aliases) + kernels
    source += tail
    after = u.functions(source)
    added = {"readonly_previous_" + name for name in TARGETS} | set(additions)
    u.need(set(after) == set(before) | added, "complete inherited and added function population")
    changed = [name for name in before if before[name] != after[name]]
    u.need(changed == list(TARGETS), "only the two validation functions change")
    inverse = source[:-len(tail)]
    for name in reversed(TARGETS):
        inverse = inverse.replace(replacements[name], before[name], 1)
    u.need(inverse == parent, "complete byte inverse to the parent")
    closures = readonly_closures(after, json.loads(contract_raw), u)
    u.need(after["tversion"] == before["tversion"], "public error-reporting accessor remains unchanged")
    inputs = {}
    for path in (Path(parent_path).resolve(), HERE / "source-lock.json", HERE / "kernels.hepta",
                 READER, CONTRACT, Path(__file__).resolve()):
        raw = u.read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=u.sha(raw))
    u.need(u.read(parent_path) == parent and u.read(HERE / "source-lock.json") == lock_raw
           and u.read(HERE / "kernels.hepta") == kernels and u.read(CONTRACT) == contract_raw,
           "all composition inputs remain unchanged")
    report = dict(schema="heptatorch.rankn-readonly-validation.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE_AND_READONLY_CLOSURES",
        source_sha256=u.sha(source), source_bytes=len(source), parent_source_sha256=u.sha(parent),
        parent_functions=len(before), functions=len(after), changed_parent_functions=changed,
        added_functions=sorted(added), unchanged_parent_functions=len(before)-len(TARGETS),
        complete_parent_inverse=True, original_validator_bodies_retained=True,
        original_readonly_allowlists_unchanged=True, readonly_closures=closures,
        invalid_version_returns_false_without_error_write=True,
        public_version_accessor_unchanged=True, inputs=inputs,
        native_executed=False, torch_executed=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions must be enabled")
    source, report = compose(args.parent.resolve(strict=True), args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions",
                     "changed_parent_functions", "complete_parent_inverse")}, sort_keys=True))


if __name__ == "__main__":
    main()
