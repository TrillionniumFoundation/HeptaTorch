#!/usr/bin/env python3
"""Combine the complete F64 clone-chain variant with exact common2769."""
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
PARENT = "54904ad52c69019a46b54ae66779371d0d40d5ef74db0d286333731efdcf9785"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
F64 = "tools/current_runtime/f64_clone_autograd_v1/compose.py"
DISPATCH = "tools/current_runtime/f64_clone_dispatch_v2/compose.py"
CHAIN = "tools/current_runtime/f64_clone_chain_v1/compose.py"
CHAIN_LOCK = "tools/current_runtime/f64_clone_chain_v1/source-lock.json"
OWN = ("compose.py", "build.py", "source-lock.json")
PREFIX = "f64clonechain_"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'\{"function":"([A-Za-z0-9_]+)"\}')


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(), "ordinary complete source: " + str(path))
    raw = path.read_bytes()
    b = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == a.st_size and all(getattr(a, k) == getattr(b, k) for k in fields),
         "stable whole source: " + str(path))
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique function census")
    return result


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == raw, "whole imported producer unchanged")
    return value


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    return tuple(sorted({HERE / n for n in OWN} | {ROOT / n for n in lock["producer_files"]}))


def inverse(source, lock):
    bodies = functions(source)
    suffix = b"".join(bodies[n] for n in lock["added_functions"])
    need(source.endswith(suffix), "entire ordered original chain suffix")
    recovered = source[:-len(suffix)]
    for name in reversed(lock["changed_functions"]):
        alias = PREFIX + "previous_" + name
        old = bodies[alias].replace(("fn " + alias + "(").encode(), ("fn " + name + "(").encode(), 1)
        need(identity(old) == lock["original_bodies"][name], "complete original declaration-only alias: " + name)
        need(recovered.count(bodies[name]) == 1, "one whole chain inverse site")
        recovered = recovered.replace(bodies[name], old, 1)
    need(identity(recovered) == lock["parent"] and identity(recovered)["sha256"] == PARENT,
         "every original common2769 byte recovered")
    return recovered


def validate(parent, strict, variant, source, lock, common, chain, f64):
    before, old, donor, after = map(functions, (parent, strict, variant, source))
    need((len(before), len(old), len(donor), len(after)) == (2769, 2725, 2733, 2777),
         "entire four-source native populations")
    chain_lock = json.loads(read(ROOT / CHAIN_LOCK))
    changed, added = chain_lock["changed_functions"], chain_lock["added_functions"]
    need(changed == lock["changed_functions"] and added == lock["added_functions"]
         and len(changed) == 5 and len(added) == 8, "entire fixed donor change population")
    need(identity(strict) == lock["strict_parent"] and identity(variant) == lock["chain_variant"]
         and identity(parent) == lock["parent"] and identity(source) == lock["source"],
         "all complete exact sources")
    need(chain.inverse(variant, chain_lock, f64) == strict, "entire original2733 donor inverse")
    need(all(before[n] == old[n] for n in changed), "all five original common and donor targets identical")
    need(set(added).isdisjoint(before) and set(after) == set(before) | set(added),
         "all eight additions disjoint from every old common function")
    actual_changed = [n for n in before if before[n] != after[n]]
    need(set(actual_changed) == set(changed) and len(actual_changed) == 5,
         "all and only five declared complete changes")
    need(all(after[n] == donor[n] for n in changed + added),
         "all thirteen whole HIA bodies identical to the original chain variant")
    need(inverse(source, lock) == parent, "entire common2769 parent inverse")
    declared = set(lock["declared_external_dependencies"])
    current, reached_external = common.closure(after, changed + added, declared)
    original, original_external = common.closure(donor, changed + added, declared)
    need(original == chain_lock["actual_dependency_closure"] and len(original) == 336,
         "all original336 whole donor dependencies")
    need(set(original) <= set(current), "every original donor dependency survives")
    different, introduced, unchanged = {}, {}, {}
    for name, pin in current.items():
        if name not in original:
            need(name in before and after[name] == before[name],
                 "additional callee is an unchanged complete common body: " + name)
            introduced[name] = pin
        elif original[name] != pin:
            need(name in lock["reviewed_overlaps"] and after[name] == before[name],
                 "only explicitly reviewed whole common dependencies differ: " + name)
            selected = lock["reviewed_overlaps"][name]
            need(selected["original"] == original[name] and selected["common"] == pin,
                 "both complete overlapping dependency bodies pinned: " + name)
            aliases = selected["complete_original_body_aliases"]
            need(len(aliases) == 1 and aliases[0] in before
                 and before[aliases[0]].replace(("fn " + aliases[0] + "(").encode(),
                      ("fn " + name + "(").encode(), 1) == donor[name],
                 "whole original dependency retained as an exact declaration-only alias: " + name)
            different[name] = selected
        else:
            unchanged[name] = pin
    need(current == lock["complete_dependency_closure"] and len(current) == 355
         and different == lock["reviewed_overlaps"] and len(different) == 7
         and introduced == lock["additional_common_dependencies"] and len(introduced) == 19
         and len(unchanged) == 329, "complete explicit donor/common dependency join")
    need(reached_external == lock["complete_external_dependency_closure"]
         and set(original_external) <= set(reached_external), "entire reached machine-external closure")
    bool_lock = json.loads(read(ROOT / "tools/current_runtime/common2764_bool_bitwise_v1/source-lock.json"))
    bool_roots = ["rankn_i64_bitwise_tensor", *sorted(n for n in before if n.startswith("rankn_bool_bitwise_"))]
    parent_bool, parent_bool_external = common.closure(before, bool_roots, declared)
    current_bool, current_bool_external = common.closure(after, bool_roots, declared)
    need(parent_bool == bool_lock["complete_dependency_closure"]
         and len(parent_bool) == 347 and parent_bool_external == bool_lock["complete_external_dependency_closure"],
         "all original347 complete Bool common dependencies")
    need(all(after[n] == before[n] for n in bool_roots), "all actual Bool kernels and I64 fallback unchanged")
    bool_overlaps = {n:dict(before=pin, after=current_bool[n]) for n, pin in parent_bool.items()
                     if current_bool[n] != pin}
    need(set(parent_bool) <= set(current_bool)
         and set(bool_overlaps) <= set(changed)
         and current_bool == lock["combined_bool_dependency_closure"]
         and bool_overlaps == lock["bool_chain_dependency_overlaps"]
         and parent_bool_external == current_bool_external,
         "all shared Bool dependencies explicitly rebound to the complete final source")
    for name in set(current_bool) - set(parent_bool):
        need(name in added or (name in before and after[name] == before[name]),
             "all additional Bool closure members belong to this exact combination")
    restored_argument = after["command_argument"].replace(
        b'{"function":"f64clonechain_parent_valid"}', b'{"function":"f64clone_leaf_valid"}', 1)
    need(restored_argument == before["command_argument"],
         "strict F64 opcode18 selected-only CFG complete inverse")
    commands = {n:identity(b) for n,b in before.items() if n == "command" or n.endswith("_command")}
    need(all(after[n] == before[n] for n in commands), "every original full command handler unchanged")
    need(after["graph_collect_since"] == before["graph_collect_since"]
         and after["tensor_row_release"] == before["tensor_row_release"]
         and after["f64ad_seed"] == before["f64ad_seed"]
         and after["f64clone_gradient_copy"] == before["f64clone_gradient_copy"],
         "whole current collector, release, singleton seed repair and identity-copy policies unchanged")
    return dict(complete_common2769_inverse=True, complete_original2733_inverse=True,
        changed_functions=changed, added_functions=added, unchanged_common_functions=2764,
        all_thirteen_original_chain_bodies_preserved=True,
        complete_dependency_closure=current, reviewed_overlaps=different,
        additional_common_dependencies=introduced, unchanged_original_dependencies=unchanged,
        complete_external_dependency_closure=reached_external,
        combined_bool_dependency_closure=current_bool, bool_chain_dependency_overlaps=bool_overlaps,
        all_original347_Bool_dependencies_preserved_or_explicitly_composed=True,
        every_original_complete_command_handler=commands,
        strict_selected_only_dispatcher_CFG_preserved=True, no_new_opcode_or_descriptor_field=True)


def combine(parent, strict, variant, lock, common, chain, f64):
    before, donor = functions(parent), functions(variant)
    source = parent
    for name in lock["changed_functions"]:
        need(source.count(before[name]) == 1, "one entire native replacement site")
        source = source.replace(before[name], donor[name], 1)
    source += b"".join(donor[n] for n in lock["added_functions"])
    return source, validate(parent, strict, variant, source, lock, common, chain, f64)


def structural(parent, source, lock, parent_report, common):
    structure = common.structural(parent, source)
    before, after = functions(parent), functions(source)
    h = common.module(ROOT / common.CHECKER, "chain_union_complete_external_checker")
    need(h.external(before) == h.external(after) == set(lock["declared_external_dependencies"]),
         "all complete inherited machine-external declarations unchanged")
    old = parent_report["complete_original_union_report"]["structure"]["new_readonly_closures"]
    need(sorted(old) == lock["previous_additional_readonly_roots"],
         "all eleven previously added common read-only roots retained")
    readonly = common.module(ROOT / common.READONLY, "chain_union_complete_readonly_checker")
    contract = json.loads(read(ROOT / common.CONTRACT))
    allow = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    previous_contract = {"readonly_closures":{n:{"opcodes":allow} for n in old}}
    actual_before = readonly.readonly_closures(before, previous_contract, types.SimpleNamespace(need=need))
    need(actual_before == old, "complete original additional read-only closures rechecked")
    roots = [*old, PREFIX+"link_valid", PREFIX+"chain_leaf", PREFIX+"parent_valid"]
    current_contract = {"readonly_closures":{n:{"opcodes":allow} for n in roots}}
    actual_after = readonly.readonly_closures(after, current_contract, types.SimpleNamespace(need=need))
    need(len(actual_after) == 14, "all eleven previous and three new complete read-only closures")
    structure["all_previous_and_new_additional_readonly_closures"] = actual_after
    structure["complete_previous_additional_readonly_closures"] = actual_before
    return structure


def compose(parent_path, expected_parent_sha256=PARENT, parent2764=None, parent2699=None, parent2712=None):
    need(expected_parent_sha256 == PARENT and all(p is not None for p in (parent2764,parent2699,parent2712)),
         "exact common2769 and three complete independently fixed ancestor inputs required")
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.common2769-f64-clone-chain.source-lock.v1"
         and lock["parent"]["sha256"] == PARENT, "exact complete source domain")
    captured = {str(p):identity(read(p)) for p in source_paths()}
    for name,pin in lock["producer_files"].items():
        need(captured[str(ROOT/name)] == pin, "entire fixed producer: " + name)
    paths = [Path(p).resolve(strict=True) for p in (parent_path,parent2764,parent2699,parent2712)]
    contents = [read(p) for p in paths]
    for p,raw,key in zip(paths,contents,("parent","common2764","common2699","common2712")):
        need(identity(raw) == lock[key], "whole fixed actual source: " + key)
        captured[str(p)] = identity(raw)
    common = module(ROOT/COMMON, "chain_union_complete_common2769")
    reproduced, parent_report = common.compose(paths[1], common.PARENT, paths[2], paths[3])
    need(reproduced == contents[0], "entire common2769 independently regenerated through all original proofs")
    f64 = module(ROOT/F64, "chain_union_complete_original_f64")
    direct, direct_report = f64.compose(paths[3], f64.PARENT, ROOT)
    dispatch = module(ROOT/DISPATCH, "chain_union_complete_original_dispatch")
    strict, dispatch_report = dispatch.compose_bytes(direct, ROOT)
    chain = module(ROOT/CHAIN, "chain_union_complete_original_chain")
    variant, chain_report = chain.compose_bytes(strict, ROOT)
    source, proof = combine(contents[0], strict, variant, lock, common, chain, f64)
    structure = structural(contents[0], source, lock, parent_report, common)
    for report in (parent_report,direct_report,dispatch_report,chain_report):
        for path,pin in report["inputs"].items():
            pin = {k:pin[k] for k in ("bytes","sha256")}
            need(captured.setdefault(path,pin) == pin and identity(read(path)) == pin,
                 "every complete ancestor and donor producer has one unchanged identity")
    bodies = functions(source)
    corruptions = [
        ("remove-original-backward-alias",
         source.replace(bodies[PREFIX+"previous_f64clone_root_backward"], b"", 1)),
        ("drop-strict-parent-order", source.replace(bodies[PREFIX+"link_valid"],
         bodies[PREFIX+"link_valid"].replace(b"compare.lt(v220,fields_node)",
                                             b"compare.le(v220,fields_node)", 1), 1)),
        ("change-original-Bool-body", source.replace(bodies["rankn_bool_bitwise_value"],
         bodies["rankn_bool_bitwise_value"].replace(b'"value":1}',b'"value":2}',1),1)),
        ("change-common-collector", source.replace(bodies["graph_collect_since"],
         bodies["graph_collect_since"].replace(b'"function":"typedclone2696_collector_dispatch"',
                                               b'"function":"tensor_row_release"',1),1)),
    ]
    controls=[]
    for label,bad in corruptions:
        need(bad != source, "actual full-source corruption: " + label)
        try:
            validate(contents[0],strict,variant,bad,dict(lock,source=identity(bad)),common,chain,f64)
        except (ValueError,KeyError) as error:
            controls.append(dict(name=label,status="PASS_EXPECTED_REJECTION",error=str(error),
                                 complete_candidate_source_identity_rebound=True))
        else:
            raise ValueError("corrupt combination accepted: " + label)
    need(all(identity(read(p)) == pin for p,pin in captured.items()), "all entire inputs unchanged after composition")
    return source,dict(schema="heptatorch.common2769-f64-clone-chain.source-admission.v1",
        status="PASS_COMPLETE_COMMON2777_SOURCE_INVERSES_AND_SHARED_CLOSURES",
        functions=2777,source=identity(source),parent=identity(contents[0]),proof=proof,structure=structure,
        complete_original_common2769_report=parent_report,
        complete_original_direct_f64_report=direct_report,
        complete_original_strict_dispatch_report=dispatch_report,
        complete_original_clone_chain_report=chain_report,
        private_source_corruption_controls=controls,inputs=captured,all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,
        other_image_qualification_transferred=False,full_pytorch_rewrite_complete=False)


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--expected-parent-sha256",default=PARENT)
    p.add_argument("--parent2764",type=Path,required=True)
    p.add_argument("--parent2699",type=Path,required=True)
    p.add_argument("--parent2712",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    source,report=compose(a.parent,a.expected_parent_sha256,a.parent2764,a.parent2699,a.parent2712)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions")},sort_keys=True))


if __name__=="__main__":
    main()
