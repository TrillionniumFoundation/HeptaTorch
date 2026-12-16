#!/usr/bin/env python3
"""Compose the fixed common2678 retained leaf-layout repair, with full inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7"
PREFIX = "retainedlayout_"
OWN_INPUTS = ("compose.py", "emit.py", "kernels.hepta", "emission.json", "source-lock.json")


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
         == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns),
         "stable complete source read: " + str(path))
    need(len(raw) == before.st_size and (expected is None or sha(raw) == expected), "complete source identity: " + str(path))
    return raw


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def functions(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {match[1].decode(): match[0] for match in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete source functions")
    return result


def renamed(raw, old, new):
    marker, replacement = ("fn " + old + "(").encode(), ("fn " + new + "(").encode()
    need(raw.count(marker) == 1 and replacement not in raw, "one declaration-only inverse")
    return raw.replace(marker, replacement, 1)


def closure(bodies, roots):
    pending, found = list(roots), {}
    while pending:
        name = pending.pop()
        if name in found:
            continue
        need(name in bodies, "complete transitive dependency is defined: " + name)
        found[name] = sha(bodies[name])
        pending.extend(callee.decode() for callee in re.findall(rb'"function":"([^"]+)"', bodies[name]))
    return {name: found[name] for name in sorted(found)}


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    return [*(HERE / name for name in OWN_INPUTS), *(ROOT / name for name in sorted(lock["producer_files"]))]


def inverse(source):
    lock = json.loads(read(HERE / "source-lock.json"))
    emitted = json.loads(read(HERE / "emission.json", lock["emission_sha256"]))
    bodies = functions(source)
    added = sorted(emitted["additions"])
    suffix = b"".join(bodies[name] for name in added)
    need(source.endswith(suffix), "entire ordered added-function suffix")
    recovered = source[:-len(suffix)]
    for name, row in emitted["replacements"].items():
        alias = row["alias"]
        old = renamed(bodies[alias], alias, name)
        need(sha(old) == row["before_sha256"] and sha(bodies[name]) == row["after_sha256"],
             "complete original body and exact replacement: " + name)
        need(recovered.count(bodies[name]) == 1, "one complete replacement in original prefix")
        recovered = recovered.replace(bodies[name], old, 1)
    need(identity(recovered) == lock["parent_source"] and sha(recovered) == PARENT,
         "every original common2678 byte recovered")
    return recovered


def check(parent, source, emitted, lock, readonly, routing, contract):
    before, after = functions(parent), functions(source)
    changes, additions = set(emitted["replacements"]), set(emitted["additions"])
    need(len(before) == 2678 and set(after) == set(before) | additions and not set(before) & additions,
         "complete parent and explicitly added function census")
    need(len(after) == emitted["functions"] and identity(source) == lock["source"], "fixed complete successor identity")
    for name, body in before.items():
        if name in changes:
            row = emitted["replacements"][name]
            need(renamed(after[row["alias"]], row["alias"], name) == body
                 and sha(after[name]) == row["after_sha256"], "whole changed body alias and replacement: " + name)
        else:
            need(after[name] == body, "every unchanged original function byte: " + name)
    for name, expected in emitted["additions"].items():
        need(sha(after[name]) == expected, "whole added function identity: " + name)
    need(inverse(source) == parent, "full parent prefix, separators, order and bodies recovered")
    dependencies = closure(after, sorted(changes | additions))
    need(dependencies == lock["actual_dependency_closure"], "all actual native transitive dependencies locked")
    arities = {}
    for name, body in after.items():
        args = re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1]
        arities[name] = 0 if not args else len(args.split(b","))
    for name in changes:
        old_signature = re.match(rb"^fn [^(]+\(([^)]*)\)([^\n]+)", before[name])
        new_signature = re.match(rb"^fn [^(]+\(([^)]*)\)([^\n]+)", after[name])
        need([arg.split(b":")[-1] for arg in old_signature[1].split(b",")]
             == [arg.split(b":")[-1] for arg in new_signature[1].split(b",")]
             and old_signature[2] == new_signature[2], "unchanged complete function ABI: " + name)
    for name in changes | additions:
        for args, callee in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}', after[name]):
            count = 0 if not args else len(args.split(b","))
            need(count == arities[callee.decode()], (name, "complete emitted call signature", callee.decode(), count))
    old_routes, new_routes = routing.partition(before), routing.partition(after)
    need(old_routes == new_routes, "entire identical u64 command partition and all19 dispatcher models")
    need(set(new_routes["exact_routes"]) == {str(n) for n in range(60010, 60028)}
         and new_routes["exact_routes"]["60025"]["handler"] == "stridedretain60025_command"
         and new_routes["exact_routes"]["60026"]["handler"] == "rankn_logical_not_command"
         and new_routes["exact_routes"]["60027"]["handler"] == "rankn_typed_classify_command",
         "retained/logical-not/classification have separate unchanged allocated routes")
    dispatchers = {name: sha(body) for name, body in before.items() if name == "command" or name.endswith("_command")}
    need(all(after[name] == before[name] for name in dispatchers), "every whole original command body, including unsupported/error order")
    u = types.SimpleNamespace(need=need)
    original_readonly = readonly.readonly_closures(before, contract, u)
    current_readonly = readonly.readonly_closures(after, contract, u)
    allowlist = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    extra_contract = dict(readonly_closures={name: dict(opcodes=allowlist) for name in lock["readonly_roots"]})
    extra_readonly = readonly.readonly_closures(after, extra_contract, u)
    return dict(complete_parent_inverse=True, all_changed_original_bodies_retained=True,
        changed_parent_functions=sorted(changes), added_functions=sorted(additions),
        unchanged_parent_functions=len(before) - len(changes), actual_dependency_closure=dependencies,
        complete_routing=new_routes, unchanged_command_bodies=dispatchers,
        parent_readonly_closures=original_readonly, original_readonly_closures=current_readonly,
        repair_readonly_closures=extra_readonly, original_readonly_opcode_allowlists_unchanged=True,
        all_emitted_call_signatures_checked=True, legacy_leaf_and_seed_validators_unchanged=True)


def compose(parent_path, expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, "explicit fixed common2678 parent; no implicit promotion")
    inputs, contents = {}, {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        inputs[str(path)] = identity(raw)
        contents[str(path)] = raw
        return raw
    lock_raw = capture(HERE / "source-lock.json")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.retained-leaf-layout.source-lock.v1"
         and lock["parent_source"]["sha256"] == PARENT, "complete fixed repair source lock")
    parent = capture(parent_path, PARENT)
    for name in OWN_INPUTS:
        if name != "source-lock.json":
            capture(HERE / name)
    for name, expected in lock["producer_files"].items():
        capture(ROOT / name, expected["sha256"])
    emitted = json.loads(contents[str((HERE / "emission.json").resolve())])
    need(sha(contents[str((HERE / "emission.json").resolve())]) == lock["emission_sha256"], "entire fixed emission proof")
    kernels = contents[str((HERE / "kernels.hepta").resolve())]
    need(sha(contents[str((HERE / "emit.py").resolve())]) == lock["generator_sha256"],
         "whole fixed repair source generator")
    generator = module(HERE / "emit.py", "retained_layout_complete_emitter")
    generated, derivations = generator.generate(parent)
    need(kernels == generated and emitted == derivations, "regenerated whole kernels and every full-body inverse")
    need(sha(kernels) == emitted["kernels_sha256"], "complete frozen kernels identity")
    old, new = functions(parent), functions(kernels)
    source = parent
    for name in emitted["replacements"]:
        need(source.count(old[name]) == 1, "one complete replaced source function")
        source = source.replace(old[name], new[name], 1)
    source += b"".join(new[name] for name in sorted(emitted["additions"]))
    readonly = module(ROOT / "tools/current_runtime/rankn_readonly_validation_v1/compose.py", "retained_layout_original_readonly")
    routing = module(ROOT / "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py", "retained_layout_original_routes")
    contract = json.loads(capture(ROOT / "tests/common2019_original35_v1/source-contract.json"))
    proof = check(parent, source, emitted, lock, readonly, routing, contract)
    controls = []
    bodies = functions(source)
    corruptions = [
        ("new-gradient-copy-byte", source.replace(bodies[PREFIX + "gradient_copy"], bodies[PREFIX + "gradient_copy"].replace(b'"value":16}', b'"value":24}', 1), 1)),
        ("retained-command-byte", source.replace(bodies["stridedretain60025_command"], bodies["stridedretain60025_command"].replace(b'"value":1}', b'"value":2}', 1), 1)),
        ("old-alias-body", source.replace(bodies[PREFIX + "previous_strided60015_node_valid"], bodies[PREFIX + "previous_strided60015_node_valid"].replace(b'"value":1}', b'"value":2}', 1), 1)),
        ("remove-final-function", source[:-len(bodies[sorted(emitted["additions"])[-1]])]),
        ("changed-parent-layout-validator", source.replace(bodies["rankn_as_strided_vjp_nonoverlap"], bodies["rankn_as_strided_vjp_nonoverlap"].replace(b'"value":1}', b'"value":2}', 1), 1)),
    ]
    for name, candidate in corruptions:
        need(candidate != source, "real byte corruption: " + name)
        try:
            control_lock = dict(lock, source=identity(candidate))
            check(parent, candidate, emitted, control_lock, readonly, routing, contract)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="EXPECTED_REJECTION", error=str(error),
                                 candidate_identity_rebound_to_exercise_deeper_predicates=True))
        else:
            raise ValueError("corrupted successor accepted: " + name)
    need(all(read(path) == raw for path, raw in contents.items()), "every composition input unchanged after all checks")
    report = dict(schema="heptatorch.retained-leaf-layout.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE_LAYOUT_REPAIR_ROUTES_AND_READONLY",
        source_sha256=sha(source), source_bytes=len(source), parent_source_sha256=PARENT,
        parent_functions=2678, functions=len(bodies), inputs=inputs, proof=proof, corruption_controls=controls,
        inherited_leaf_numel_cap=256, leaf_numel_cap_source="unchanged complete strided60015_leaf_valid body",
        new_leaf_scope="F32 rank5..64, complete old structure/binding predicates, <=256 elements, non-overlapping geometry",
        new_endpoint_scope=["60025 retained as_strided leaf and chain", "60020 direct-leaf clone"],
        old_contiguous_gradient_algorithms_used_unchanged=True,
        no_new_opcode_or_wire_version=True, native_executed=False, torch_executed=False,
        native_qualification=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True, type=Path)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        source, report = compose(args.parent, args.expected_parent_sha256)
        if not args.report_only:
            (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    except Exception as error:
        (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL_SOURCE_COMPOSITION", error=repr(error),
            traceback=traceback.format_exc(), native_executed=False), sort_keys=True, indent=2) + "\n")
        raise
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "source_bytes", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
