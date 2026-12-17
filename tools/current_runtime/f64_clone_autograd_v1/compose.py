#!/usr/bin/env python3
"""Admit the complete fixed2712 F64 clone successor and its exact inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
OWN = ("compose.py", "emit.py", "kernels.hepta", "emission.json", "source-lock.json")
CHECKER = "tools/current_runtime/f64_autograd_retained_v1/source-checker.py"
BLOCKS = "tools/current_runtime/f64_autograd_retained_v1/compose.py"
ROUTES = "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py"
READONLY = "tools/current_runtime/rankn_readonly_validation_v1/compose.py"
CONTRACT = "tests/common2019_original35_v1/source-contract.json"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).absolute()
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == a.st_size and all(getattr(a, n) == getattr(b, n) for n in fields),
         "stable full file: " + str(path))
    need(expected is None or identity(raw) == expected, "exact whole input: " + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def functions(raw):
    rows = list(re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)),
         "every complete native function represented exactly once")
    return result


def closure(bodies, roots):
    pending, result = list(roots), {}
    while pending:
        name = pending.pop()
        if name in result:
            continue
        need(name in bodies, "every complete transitive callee is defined: " + name)
        body = bodies[name]
        result[name] = identity(body)
        pending.extend(n.decode() for n in re.findall(rb'"function":"([^"]+)"', body))
    return dict(sorted(result.items()))


def source_paths(repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    lock = json.loads(read(HERE / "source-lock.json"))
    return tuple(sorted([*(HERE / name for name in OWN),
                         *(root / name for name in lock["producer_files"])]))


def inverse(source, lock):
    bodies = functions(source)
    additions = lock["added_functions"]
    suffix = b"".join(bodies[name] for name in additions)
    need(source.endswith(suffix), "complete original ordered addition suffix")
    restored = source[:-len(suffix)]
    for name in reversed(lock["changed_functions"]):
        alias = "f64clone_previous_" + name
        original = bodies[alias].replace(("fn " + alias + "(").encode(),
                                         ("fn " + name + "(").encode(), 1)
        need(identity(original) == lock["original_bodies"][name],
             "entire declaration-only original fallback: " + name)
        need(restored.count(bodies[name]) == 1, "one complete wrapper inverse: " + name)
        restored = restored.replace(bodies[name], original, 1)
    need(identity(restored) == lock["parent_source"] and identity(restored)["sha256"] == PARENT,
         "entire original2712 source, including every separator and function order")
    return restored


def check(parent, source, kernels, lock, h, blocks, routing, readonly, contract):
    old, new = functions(parent), functions(source)
    authored = functions(kernels)
    need(len(old) == 2712 and len(new) == lock["functions"], "whole parent and successor populations")
    need(set(new) == set(old) | set(lock["added_functions"]), "complete disjoint addition census")
    changed = [name for name in old if old[name] != new[name]]
    need(set(changed) == set(lock["changed_functions"]), "only the seven declared native wrappers change")
    need(set(authored) == set(lock["changed_functions"]) | set(lock["added_functions"]),
         "all authored wrappers, new helpers and complete original aliases present")
    need(all(new[name] == body for name, body in authored.items()), "every authored kernel equals its complete emitted body")
    need(inverse(source, lock) == parent, "whole exact parent inverse")
    need(identity(source) == lock["source"] and identity(kernels) == lock["kernels"],
         "complete fixed source and kernel identities")
    actual = closure(new, list(authored))
    need(actual == lock["actual_dependency_closure"], "all actual transitive native dependency identities")
    blocks.validate_blocks(h, authored, new)
    signatures = {}
    for name, body in new.items():
        args = re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1]
        signatures[name] = len(args.split(b",")) if args else 0
    calls = 0
    for name, body in authored.items():
        for arguments, callee in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}', body):
            arity = len(arguments.split(b",")) if arguments else 0
            need(arity == signatures[callee.decode()], "exact emitted native call ABI: " + name)
            calls += 1
    need(h.external(old) == h.external(new), "no new external native dependency")
    before_routes, after_routes = routing.partition(old), routing.partition(new)
    need(before_routes == after_routes, "entire original u64 dispatcher partition")
    commands = {name: identity(body) for name, body in old.items()
                if name == "command" or name.endswith("_command")}
    need(all(new[name] == old[name] for name in commands), "all old command bodies and admission order unchanged")
    unchanged = ("f64ad_seed", "f64ad_empty_like", "f64ad_accumulate", "f64ad_assign",
                 "f64ad_vjp_word", "record", "record_body", "graph_node_release", "graph_collect_since")
    need(all(new[name] == old[name] for name in unchanged), "all existing arithmetic, seed and shared ownership bodies unchanged")
    u = types.SimpleNamespace(need=need)
    original_readonly = readonly.readonly_closures(old, contract, u)
    successor_readonly = readonly.readonly_closures(new, contract, u)
    need(original_readonly == successor_readonly, "every original read-only closure unchanged")
    allow = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    extra = readonly.readonly_closures(new, {"readonly_closures": {
        name: {"opcodes": allow} for name in ("f64clone_leaf_valid", "f64clone_copy_valid",
                                               "f64clone_contract_matches", "f64ad_node_valid")}}, u)
    return dict(complete_parent_inverse=True, all_original_fallback_bodies_preserved=True,
        actual_dependency_closure=actual, changed_functions=changed,
        added_functions=lock["added_functions"], entire_public_routing=after_routes,
        all_complete_command_bodies_unchanged=commands,
        original_readonly_closures=successor_readonly, new_readonly_closures=extra,
        complete_emitted_call_ABIs=calls, complete_functions_checked=len(authored),
        unchanged_original_core_bodies={name: identity(new[name]) for name in unchanged},
        no_new_externals=True, no_new_descriptor_fields=True)


def compose(parent_path, expected_parent_sha256=PARENT, repository=None):
    need(expected_parent_sha256 == PARENT, "explicit exact common2712 parent")
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    captured = {}

    def capture(path, expected=None):
        path = Path(path).absolute()
        raw = read(path, expected)
        need(captured.setdefault(str(path), raw) == raw, "one stable source input identity")
        return raw

    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.f64-clone-autograd.source-lock.v1", "whole fixed source-lock schema")
    parent = capture(parent_path, lock["parent_source"])
    for name in OWN:
        if name != "source-lock.json":
            capture(HERE / name)
    for name, pin in lock["producer_files"].items():
        capture(root / name, pin)
    need(identity(captured[str(HERE / "emit.py")]) == lock["emitter"], "whole exact native emitter")
    emitter = module(HERE / "emit.py", "f64clone_fixed_emitter")
    source, kernels, emission = emitter.generate(parent, root)
    need(kernels == captured[str(HERE / "kernels.hepta")]
         and emission == json.loads(captured[str(HERE / "emission.json")]),
         "all emitted native bodies and complete original inverses regenerated")
    need(identity(captured[str(HERE / "emission.json")]) == lock["emission"], "entire fixed emission record")
    h = module(root / CHECKER, "f64clone_original_source_checker")
    blocks = module(root / BLOCKS, "f64clone_original_block_checker")
    routing = module(root / ROUTES, "f64clone_original_all_u64_routes")
    readonly = module(root / READONLY, "f64clone_original_readonly")
    contract = json.loads(captured[str(root / CONTRACT)])
    proof = check(parent, source, kernels, lock, h, blocks, routing, readonly, contract)
    bodies = functions(source)
    controls = []
    variants = [
        ("remove-original-backward-alias", source.replace(bodies["f64clone_previous_f64ad_backward"], b"", 1)),
        ("replace-identity-value-load", source.replace(bodies["f64clone_gradient_copy"],
            bodies["f64clone_gradient_copy"].replace(b'"function":"tget"', b'"function":"taddr"', 1), 1)),
        ("remove-real-version-mutation", source.replace(bodies["f64clone_gradient_copy"],
            bodies["f64clone_gradient_copy"].replace(b'"function":"bump_version"', b'"function":"tversion"', 1), 1)),
        ("change-original-seed", source.replace(bodies["f64ad_seed"],
            bodies["f64ad_seed"].replace(b'"function":"bump_version"', b'"function":"tversion"', 1), 1)),
        ("change-old-retained-route", source.replace(bodies["stridedretain60025_command"],
            bodies["stridedretain60025_command"].replace(b'"value":1}', b'"value":2}', 1), 1)),
    ]
    for name, candidate in variants:
        need(candidate != source, "actual source corruption: " + name)
        rebound = dict(lock, source=identity(candidate))
        try:
            check(parent, candidate, kernels, rebound, h, blocks, routing, readonly, contract)
        except (ValueError, KeyError) as exc:
            controls.append(dict(name=name, status="PASS_EXPECTED_REJECTION", error=str(exc),
                                 complete_candidate_source_identity_rebound=True))
        else:
            raise ValueError("invalid private source accepted: " + name)
    need(all(read(path) == raw for path, raw in captured.items()), "all captured producer and parent bytes unchanged")
    return source, dict(schema="heptatorch.f64-clone-autograd.source-admission.v1",
        status="PASS_COMPLETE_PARENT_INVERSE_AND_F64_CLONE_SOURCE_ONLY",
        source=identity(source), parent=identity(parent), functions=len(bodies), proof=proof,
        private_corruption_controls=controls,
        inputs={path: identity(raw) for path, raw in captured.items()},
        all_complete_inputs_unchanged=True, native_executed=False, Torch_executed=False,
        numerical_qualification_granted=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256, args.repository)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
