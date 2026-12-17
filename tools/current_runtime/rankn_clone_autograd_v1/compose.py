#!/usr/bin/env python3
"""Compose an independent F32 rank-N CloneBackward endpoint with full inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT = "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e"
PREFIX = "rankn_clone_ad_"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary input file: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "entire stable input: " + str(path))
    need(expected is None or sha(raw) == expected, "complete input SHA256: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "every unique complete HIA function")
    return result


def renamed(body, old, new):
    before, after = ("fn " + old + "(").encode(), ("fn " + new + "(").encode()
    need(body.startswith(before) and body.count(before) == 1, "whole declaration rename")
    return body.replace(before, after, 1)


def components():
    kernels = read(HERE / "kernels.hepta")
    emission = json.loads(read(HERE / "emission.json"))
    need(sha(kernels) == emission["kernels_sha256"], "complete frozen emitted kernels")
    funcs = functions(kernels)
    wrapped = emission["wrapped_functions"]
    wrappers = {name: renamed(funcs[PREFIX + "wrap_" + name], PREFIX + "wrap_" + name, name) for name in wrapped}
    additions = {name: body for name, body in funcs.items() if name not in {PREFIX + "wrap_" + n for n in wrapped}}
    need(len(funcs) == len(additions) + len(wrappers), "complete disjoint emission populations")
    return kernels, emission, additions, wrappers


def inverse(source, expected_parent_sha256):
    _, emission, additions, wrappers = components()
    funcs = functions(source)
    aliases = {name: PREFIX + "previous_" + name for name in wrappers}
    for name, body in wrappers.items():
        need(funcs.get(name) == body, "exact outer extension wrapper: " + name)
        need(aliases[name] in funcs, "retained complete prior body: " + name)
    for name, body in additions.items():
        need(funcs.get(name) == body, "complete emitted native function: " + name)
    tail = b"".join(funcs[alias] for alias in aliases.values()) + b"".join(additions.values())
    need(source.endswith(tail), "exact module suffix including all non-function bytes")
    recovered = source[:-len(tail)]
    for name, body in wrappers.items():
        original = renamed(funcs[aliases[name]], aliases[name], name)
        need(recovered.count(body) == 1, "one complete wrapper at original location")
        recovered = recovered.replace(body, original, 1)
    need(sha(recovered) == expected_parent_sha256, "entire parent source byte inverse")
    need(len(functions(recovered)) + len(additions) + len(wrappers) == len(funcs), "complete inverse population")
    return recovered


def compose(parent_path, expected_parent_sha256=PARENT):
    need(re.fullmatch(r"[0-9a-f]{64}", expected_parent_sha256), "explicit parent SHA256")
    parent = read(parent_path, expected_parent_sha256)
    before = functions(parent)
    kernels, emission, additions, wrappers = components()
    need(not set(additions) & set(before) and PREFIX.encode() not in parent and b'"value":60020}' not in parent,
         "fresh namespace and wire opcode")
    for name, expected in emission["dependencies"].items():
        if name != "command":
            need(name in before and sha(before[name]) == expected, "unchanged complete HIA dependency: " + name)
    spec = importlib.util.spec_from_file_location("clone_ad_checked_emitter", HERE / "emit.py")
    emitter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(emitter)
    regenerated, receipt = emitter.generate(parent, expected_parent_sha256)
    need(regenerated == kernels and receipt["derivations"] == emission["derivations"],
         "all emitted HIA and reversible original specializations regenerated exactly")
    source = parent
    previous = []
    for name, body in wrappers.items():
        need(source.count(before[name]) == 1, "one whole parent body")
        source = source.replace(before[name], body, 1)
        previous.append(renamed(before[name], name, PREFIX + "previous_" + name))
    source += b"".join(previous) + b"".join(additions.values())
    after = functions(source)
    changed = [name for name in before if before[name] != after[name]]
    need(set(changed) == set(wrappers), "only enumerated additive wrappers change")
    need(inverse(source, expected_parent_sha256) == parent, "complete literal source inverse")
    callees = set(re.findall(rb'"function":"(\w+)"', source))
    inherited_external = set(re.findall(rb'"function":"(\w+)"', parent)) - {name.encode() for name in before}
    need(callees - {name.encode() for name in after} == inherited_external,
         "all added native callees resolve; inherited owner/RNG external set unchanged")
    inputs = {}
    for path in (Path(parent_path).resolve(), HERE / "kernels.hepta", HERE / "emission.json", HERE / "emit.py",
                 Path(__file__).resolve(), emitter.DSL):
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    need(read(parent_path) == parent, "complete parent remained unchanged")
    report = dict(schema="heptatorch.rankn-clone-autograd.source-admission.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        parent_source_sha256=sha(parent), parent_functions=len(before), source_sha256=sha(source),
        source_bytes=len(source), functions=len(after), added_functions=[PREFIX + "previous_" + n for n in wrappers] + list(additions),
        changed_parent_functions=changed, unchanged_parent_functions=len(before)-len(changed),
        complete_parent_inverse=True, all_previous_bodies_retained=True, opcode=60020, graph_operation=17,
        dtype=0, ranks=[5,64], leaf_maximum_elements=256, source_maximum_elements=4096, source_maximum_view_depth=8,
        source_kinds=["contiguous_leaf", "admitted_strided_view_chain"], formats={"0":"preserve", "1":"contiguous"},
        copy_to_copy=False, higher_order=False, retained_nonleaf_gradient=False, independent_storage_and_version=True,
        numerical_python=False, native_executed=False, torch_executed=False, default_runtime_changed=False,
        full_pytorch_rewrite_complete=False, inputs=inputs)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent.resolve(strict=True), args.expected_parent_sha256)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key:value for key,value in report.items() if key != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
