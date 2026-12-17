#!/usr/bin/env python3
"""Join the complete Bool variant to the independently regenerated common2764."""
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
PARENT = "d5cbd93455e4e0ce03c84efe988a8e72d769b4964f71617f70ffa282ef11065d"
BOOL_PARENT = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
UNION_PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"
BOOL = "tools/current_runtime/rankn_bool_bitwise_v1/compose.py"
UNION = "tools/current_runtime/common2712_clone_union_v2/compose.py"
CHECKER = "tools/current_runtime/f64_autograd_retained_v1/source-checker.py"
BLOCKS = "tools/current_runtime/f64_autograd_retained_v1/compose.py"
ROUTES = "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py"
READONLY = "tools/current_runtime/rankn_readonly_validation_v1/compose.py"
CONTRACT = "tests/common2019_original35_v1/source-contract.json"
TARGET = "rankn_i64_bitwise_tensor"
ALIAS = "rankn_bool_bitwise_previous_tensor"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z0-9_]+)"\}')


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "stable whole source: " + str(path))
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique native population")
    return result


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == raw, "entire imported producer unchanged")
    return result


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    return tuple(sorted({HERE / n for n in ("compose.py", "build.py", "source-lock.json")} |
                        {ROOT / n for n in lock["producer_files"]}))


def closure(bodies, roots, allowed_externals):
    pending, result, external = list(roots), {}, set()
    while pending:
        name = pending.pop()
        if name in result:
            continue
        if name not in bodies:
            need(name in allowed_externals, "exact declared external transitive dependency: " + name)
            external.add(name)
            continue
        result[name] = identity(bodies[name])
        pending.extend(m[1].decode() for m in CALL.finditer(bodies[name]))
    return dict(sorted(result.items())), sorted(external)


def dependency_join(base, common, lock):
    original = json.loads(read(ROOT / "tools/current_runtime/rankn_bool_bitwise_v1/source-lock.json"))
    need(len(original["dependencies"]) == 324, "entire original Bool dependency census")
    different, unchanged = {}, {}
    for name, digest in original["dependencies"].items():
        need(name in base and identity(base[name])["sha256"] == digest, "whole original Bool dependency: " + name)
        need(name in common, "original Bool dependency survives the complete common source: " + name)
        if common[name] == base[name]:
            unchanged[name] = identity(base[name])
            continue
        need(name in lock["reviewed_dependencies"], "explicitly reviewed whole common dependency: " + name)
        selected = lock["reviewed_dependencies"][name]
        need(identity(base[name]) == selected["original"] and identity(common[name]) == selected["common"],
             "both complete independently frozen dependency bodies: " + name)
        alias = selected["retained_alias"]
        need(alias in common and common[alias].replace(("fn " + alias + "(").encode(),
             ("fn " + name + "(").encode(), 1) == base[name], "entire original dependency retained: " + name)
        different[name] = selected
    need(set(different) == set(lock["reviewed_dependencies"]) and len(different) == 9 and len(unchanged) == 315,
         "all and only nine explicitly reviewed dependency changes")
    old_call = b'"function":"tensor_row_release"'
    new_call = b'"function":"typedclone2696_collector_dispatch"'
    need(common["graph_collect_since"].count(new_call) == base["graph_collect_since"].count(old_call) == 2
         and common["graph_collect_since"].replace(new_call, old_call) == base["graph_collect_since"],
         "whole collector retains every byte except the two original typed dispatch sites")
    return dict(unchanged=unchanged, reviewed=different, complete_old_dependency_aliases=True,
                complete_two_collector_call_inverse=True)


def validate(parent, bool_parent, variant, source, lock):
    before, original, donor, after = map(functions, (parent, bool_parent, variant, source))
    need((len(before), len(original), len(donor), len(after)) == (2764, 2699, 2704, 2769),
         "complete actual four-source function populations")
    additions = {n: b for n, b in donor.items() if n not in original}
    need(len(additions) == 5 and ALIAS in additions and set(additions).isdisjoint(before),
         "all five original Bool additions remain disjoint")
    need([n for n in original if original[n] != donor[n]] == [TARGET]
         and before[TARGET] == original[TARGET], "one identical old dispatch entry in both complete parents")
    need(set(after) == set(before) | set(additions)
         and [n for n in before if before[n] != after[n]] == [TARGET], "all2763 other common bodies unchanged")
    need(after[TARGET] == donor[TARGET] and all(after[n] == b for n, b in additions.items()),
         "every whole Bool HIA body is identical to the qualified isolated variant")
    suffix = b"".join(additions.values())
    need(variant.endswith(suffix) and source.endswith(suffix), "entire original ordered Bool suffix preserved")
    inverse = source[:-len(suffix)]
    need(inverse.count(after[TARGET]) == 1, "one complete dispatch inverse site")
    inverse = inverse.replace(after[TARGET], before[TARGET], 1)
    need(inverse == parent and identity(inverse) == lock["parent"], "every original common2764 byte recovered")
    retained = additions[ALIAS].replace(("fn " + ALIAS + "(").encode(), ("fn " + TARGET + "(").encode(), 1)
    need(retained == before[TARGET], "whole original I64 dispatch retained under its original Bool alias")
    joined = dependency_join(original, before, lock)
    roots = [TARGET, *additions]
    h = module(ROOT / CHECKER, "common_bool_complete_external_declarations")
    declared = h.external(original)
    need(declared == h.external(before) == h.external(donor) == h.external(after),
         "all four complete original machine-external declarations are identical")
    current, current_external = closure(after, roots, declared)
    isolated, isolated_external = closure(donor, roots, declared)
    need(set(isolated) <= set(current), "entire original Bool transitive dependency closure survives")
    need(set(isolated_external) <= set(current_external), "every original reached machine external survives")
    overlaps, introduced = {}, {}
    for name, pin in current.items():
        if name in isolated and pin != isolated[name]:
            need(name in joined["reviewed"] and after[name] == before[name],
                 "only reviewed common dependencies can differ in the combined Bool closure")
            overlaps[name] = dict(isolated=isolated[name], common=pin)
        elif name not in isolated:
            need(name in before and after[name] == before[name],
                 "new transitive dependency is a complete unchanged common body")
            introduced[name] = pin
    need(set(overlaps) == set(joined["reviewed"]), "all nine dependency overlaps remain explicitly represented")
    return dict(complete_common2764_parent_inverse=True, complete_original_I64_alias=True,
                unchanged_common_functions=2763, changed_common_functions=[TARGET],
                added_functions=list(additions), full_dependency_join=joined,
                complete_dependency_closure=current, reviewed_closure_overlaps=overlaps,
                additional_common_dependencies=introduced,
                complete_external_dependency_closure=current_external,
                original_external_dependency_closure=isolated_external,
                complete_declared_external_dependencies=sorted(declared))


def combine(parent, bool_parent, variant, lock):
    need(identity(parent) == lock["parent"] and identity(bool_parent) == lock["bool_parent"]
         and identity(variant) == lock["bool_variant"], "all three complete exact source inputs")
    before, original, donor = map(functions, (parent, bool_parent, variant))
    need(parent.count(before[TARGET]) == 1, "single complete old dispatch in common source")
    suffix = b"".join(b for n, b in donor.items() if n not in original)
    source = parent.replace(before[TARGET], donor[TARGET], 1) + suffix
    return source, validate(parent, bool_parent, variant, source, lock)


def structural(parent, source):
    before, after = functions(parent), functions(source)
    h = module(ROOT / CHECKER, "common_bool_original_function_checker")
    blocks = module(ROOT / BLOCKS, "common_bool_original_block_checker")
    routes = module(ROOT / ROUTES, "common_bool_original_u64_partition")
    readonly = module(ROOT / READONLY, "common_bool_original_readonly")
    contract = json.loads(read(ROOT / CONTRACT))
    changed = {n: b for n, b in after.items() if before.get(n) != b}
    blocks.validate_blocks(h, changed, after)
    need(h.external(before) == h.external(after), "all external machine dependencies unchanged")
    arities = {}
    for name, body in after.items():
        args = re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1]
        arities[name] = len(args.split(b",")) if args else 0
    calls = 0
    for name, body in changed.items():
        for args, target in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}', body):
            need(target.decode() in arities and arities[target.decode()] == (len(args.split(b",")) if args else 0),
                 "complete combined native direct-call ABI: " + name)
            calls += 1
    visited, active = set(), set()
    def visit(name):
        need(name not in active, "whole combined direct-call cycle: " + name)
        if name in visited:
            return
        active.add(name)
        for match in CALL.finditer(after[name]):
            target = match[1].decode()
            if target in after:
                visit(target)
            else:
                need(target in h.external(before), "exact inherited external call")
        active.remove(name)
        visited.add(name)
    for name in after:
        visit(name)
    need(len(visited) == len(after), "entire native call graph consumed")
    old_routes, new_routes = routes.partition(before), routes.partition(after)
    need(old_routes == new_routes, "every original u64 route and full handler body unchanged")
    u = types.SimpleNamespace(need=need)
    old_readonly = readonly.readonly_closures(before, contract, u)
    new_readonly = readonly.readonly_closures(after, contract, u)
    need(old_readonly == new_readonly, "every original read-only closure and allowlist unchanged")
    return dict(complete_functions_checked=len(changed), complete_direct_call_ABIs=calls,
                entire_native_call_graph_acyclic=True, entire_public_routing=new_routes,
                original_readonly_closures=new_readonly, external_dependencies=sorted(h.external(after)))


def compose(parent_path, expected_parent_sha256=PARENT, parent2699=None, parent2712=None):
    need(expected_parent_sha256 == PARENT and parent2699 is not None and parent2712 is not None,
         "explicit common2764, original2699 and actual2712 sources required")
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.common2764-bool-bitwise.source-lock.v1"
         and lock["parent"]["sha256"] == PARENT and lock["bool_parent"]["sha256"] == BOOL_PARENT,
         "fixed complete source composition domain")
    captured = {str(p): identity(read(p)) for p in source_paths()}
    for relative, pin in lock["producer_files"].items():
        need(captured[str(ROOT / relative)] == pin, "whole fixed production input: " + relative)
    paths = [Path(p).resolve(strict=True) for p in (parent_path, parent2699, parent2712)]
    parent, bool_parent, ancestor = (read(p) for p in paths)
    need(identity(ancestor) == lock["union_parent"] and lock["union_parent"]["sha256"] == UNION_PARENT,
         "entire independently fixed common2712 ancestor")
    for p in paths:
        captured[str(p)] = identity(read(p))
    bool_module = module(ROOT / BOOL, "common_bool_complete_original_variant")
    variant, bool_report = bool_module.compose(paths[1], BOOL_PARENT)
    need(bool_module.inverse(variant, BOOL_PARENT) == bool_parent, "complete original Bool source inverse")
    union_module = module(ROOT / UNION, "common_bool_complete_original_union")
    reproduced, union_report = union_module.compose(paths[2], UNION_PARENT)
    need(reproduced == parent, "entire original common2764 independently regenerated")
    source, proof = combine(parent, bool_parent, variant, lock)
    need(identity(source) == lock["source"] and proof["complete_dependency_closure"] == lock["complete_dependency_closure"]
         and proof["complete_external_dependency_closure"] == lock["complete_external_dependency_closure"],
         "entire actual combined source and every complete transitive callee pinned")
    structure = structural(parent, source)
    for report in (bool_report, union_report):
        for name, pin in report["inputs"].items():
            simple = {k: pin[k] for k in ("bytes", "sha256")}
            need(captured.setdefault(name, simple) == simple and identity(read(name)) == simple,
                 "all complete ancestor and variant producer inputs remain stable")
    bodies = functions(source)
    corruptions = [
        ("remove-complete-old-I64-alias", source.replace(bodies[ALIAS], b"", 1)),
        ("change-Bool-scalar-body", source.replace(bodies["rankn_bool_bitwise_value"],
            bodies["rankn_bool_bitwise_value"].replace(b'"value":1}', b'"value":2}', 1), 1)),
        ("change-common-collector", source.replace(bodies["graph_collect_since"],
            bodies["graph_collect_since"].replace(b'"function":"typedclone2696_collector_dispatch"',
                                                b'"function":"tensor_row_release"', 1), 1)),
    ]
    controls = []
    for label, bad in corruptions:
        need(bad != source, "actual source corruption: " + label)
        try:
            validate(parent, bool_parent, variant, bad, dict(lock, source=identity(bad)))
        except (ValueError, KeyError) as error:
            controls.append(dict(name=label, status="PASS_EXPECTED_REJECTION", error=str(error)))
        else:
            raise ValueError("corrupt combined source accepted: " + label)
    need(all(identity(read(p)) == pin for p, pin in captured.items()), "all complete sources unchanged after composition")
    return source, dict(schema="heptatorch.common2764-bool-bitwise.source-admission.v1",
        status="PASS_COMPLETE_COMMON2769_SOURCE_AND_INDEPENDENT_PARENT_VARIANTS", functions=2769,
        parent=identity(parent), source=identity(source), proof=proof, structure=structure,
        complete_original_bool_report=bool_report, complete_original_union_report=union_report,
        corruption_controls=controls, inputs=captured, all_inputs_unchanged=True,
        native_executed=False, Torch_executed=False, runtime_qualified=False,
        other_image_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--parent", type=Path, required=True)
    p.add_argument("--parent2699", type=Path, required=True)
    p.add_argument("--parent2712", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    source, report = compose(a.parent, PARENT, a.parent2699, a.parent2712)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_bytes(source)
    (a.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
