#!/usr/bin/env python3
"""Compose native six-dtype isnan/isinf/isfinite with literal operation layouts."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
BASE2553 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"
PREFIX = "rankn_typed_classify_"
ALIAS = PREFIX + "previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALLEE = re.compile(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "unchanged complete source during read")
    need(expected is None or sha(raw) == expected, "explicit complete source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique native function population")
    return result


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def dependency_closure(added, previous, external):
    pending = [callee.decode() for body in added.values() for callee in CALLEE.findall(body)]
    parent, support = set(), set()
    while pending:
        name = pending.pop()
        if name in added or name in parent or name in support:
            continue
        if name in previous:
            parent.add(name)
            pending.extend(x.decode() for x in CALLEE.findall(previous[name]))
        else:
            need(name in external, "complete direct native dependency exists: " + name)
            support.add(name)
            pending.extend(x.decode() for x in CALLEE.findall(external[name]))
    return {n: sha(previous[n]) for n in sorted(parent)}, {n: sha(external[n]) for n in sorted(support)}


def inverse(source, expected_parent_sha256=BASE2553):
    need(expected_parent_sha256 == BASE2553, "fixed complete 60026 parent")
    lock = json.loads(read(HERE / "source-lock.json"))
    current = functions(source)
    wrapper = read(HERE / "command.hepta", lock["command_sha256"])
    need(current.get("command") == wrapper and ALIAS in current, "complete new command and retained original fallback")
    alias = current[ALIAS]
    previous = alias.replace(("fn " + ALIAS + "(").encode(), b"fn command(", 1)
    need(set(functions(previous)) == {"command"}, "one complete restored original command")
    pieces = []
    for filename, expected in lock["added_files"].items():
        raw = read(HERE / "added" / filename, expected)
        entries = functions(raw)
        need(len(entries) == 1 and all(current.get(n) == b for n, b in entries.items()), "complete added native body unchanged")
        pieces.append(raw)
    suffix = alias + b"".join(pieces)
    need(source.endswith(suffix), "exact complete extension suffix")
    parent = source[:-len(suffix)].replace(wrapper, previous, 1)
    need(sha(parent) == expected_parent_sha256 and len(functions(parent)) == 2553,
         "complete inverse restores every original 2553 source byte")
    return parent


def compose(parent_path, expected_parent_sha256=BASE2553):
    need(expected_parent_sha256 == BASE2553, "fixed complete 60026 parent")
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    parent = capture(parent_path, expected_parent_sha256)
    previous = functions(parent)
    need(len(previous) == 2553 and not any(n.startswith(PREFIX) for n in previous), "complete parent and vacant native namespace")
    need(re.search(rb'"value"\s*:\s*60027\b', parent) is None, "vacant opcode in complete selected parent")
    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["parent_source_sha256"] == BASE2553 and lock["opcode"] == 60027, "fixed complete parent and protocol lock")
    for name in ("compose.py", "derive.py", "emit.py"):
        capture(HERE / name)
    derivation = module(HERE / "derive.py", "typed_classify_native_derivation")
    emitter = module(HERE / "emit.py", "typed_classify_native_emitter")
    capture(derivation.PREVIOUS, derivation.PREVIOUS_SHA256)
    capture(emitter.GENERATOR, emitter.GENERATOR_SHA256)
    derived, emitted = derivation.specialize(previous), emitter.generate()
    need(not set(derived).intersection(emitted), "disjoint exact template and new algorithm functions")
    expected_bodies = {**derived, **emitted}
    added, pieces = {}, []
    for filename, expected in lock["added_files"].items():
        raw = capture(HERE / "added" / filename, expected)
        entries = functions(raw)
        need(len(entries) == 1 and not set(entries).intersection(previous) and not set(entries).intersection(added), "one distinct complete added function")
        name, body = next(iter(entries.items()))
        need(raw == body == expected_bodies.get(name), "exact complete emitted or specialized native body: " + name)
        added.update(entries)
        pieces.append(raw)
    need(set(added) == set(expected_bodies), "complete new native function census")
    external_record = lock["external_source"]
    external = functions(capture(HERE.parents[2] / external_record["path"], external_record["sha256"]))
    dependencies, supports = dependency_closure(added, previous, external)
    need(dependencies == lock["dependencies"] and supports == lock["external_native_dependencies"], "complete transitive native dependency closure")
    templates = {old: sha(previous[old]) for old, _, _, _ in derivation.recipes()}
    templates["command"] = sha(previous["command"])
    need(templates == lock["template_bodies"], "complete original unary and public dispatcher templates")
    original = previous["command"]
    alias = original.replace(b"fn command(", ("fn " + ALIAS + "(").encode(), 1)
    need(set(functions(alias)) == {ALIAS}, "one complete retained public dispatcher")
    wrapper = capture(HERE / "command.hepta", lock["command_sha256"])
    need(wrapper == derivation.wrapper(original) and set(functions(wrapper)) == {"command"}, "isolated new opcode wrapper")
    source = parent.replace(original, wrapper, 1) + alias + b"".join(pieces)
    current = functions(source)
    need(set(current) == set(previous) | set(added) | {ALIAS}, "complete successor native population")
    need([n for n in previous if previous[n] != current[n]] == ["command"], "all other 2552 original complete functions unchanged")
    need(inverse(source, expected_parent_sha256) == parent, "whole selected-parent inverse")
    for name in ["command", ALIAS, *added]:
        body = current[name]
        assigned = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        params = [item.split(b":", 1)[0] for group in re.findall(rb"^block [A-Za-z0-9_]+\(([^\n]*)\)$", body, re.M) for item in group.split(b",") if item]
        need(len(assigned + params) == len(set(assigned + params)), "unique complete SSA: " + name)
        for callee in CALLEE.findall(body):
            need(callee.decode() in current or callee.decode() in external, "every direct native callee exists")
    for path, record in inputs.items():
        need(len(read(path, record["sha256"])) == record["bytes"], "all complete input files unchanged")
    report = dict(schema="heptatorch.rankn-typed-classify.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=BASE2553, parent_functions=2553, source_sha256=sha(source), source_bytes=len(source), functions=len(current),
        added_functions=[ALIAS, *added], changed_parent_functions=["command"], unchanged_parent_functions=2552,
        complete_parent_inverse=True, complete_command_alias_inverse=True, complete_native_specialization_inverses=True,
        template_derivations=derivation.records(previous), emitted_algorithms=sorted(emitted),
        transitive_native_dependencies=len(dependencies), complete_dependency_closure=True,
        opcode=60027, protocol_version=1, actions={"1": "isnan", "2": "isinf", "3": "isfinite"},
        dtypes=[0, 1, 2, 4, 5, 6], maximum_rank=64, unary_input=True, dtype_conversion=False,
        integral_isnan_layout="original unary TensorIterator", integral_isinf_isfinite_layout="original clone Preserve",
        floating_layout="exact repaired F32/F64/half classification layouts", floating_values="four original bit-classification helpers",
        output_dtype="Bool", output_requires_grad=False, independent_output_storage_and_version=True,
        existing_gradient_input_flags_unchanged=True, existing_gradient_graphs_preserved=True,
        historical_classification_entries_unchanged=True, old_gradient_refusals_not_expanded=True, logical_not60026_unchanged=True,
        native_executed=False, runtime_qualified=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False, inputs=inputs)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=BASE2553)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "template_derivations")}, sort_keys=True))


if __name__ == "__main__":
    main()
