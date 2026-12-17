#!/usr/bin/env python3
"""Exact clone-only F64 chain successor with full parent/alias/closure proofs."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538"
PREFIX = "f64clonechain_"
OWN = ("compose.py", "emit.py", "kernels.hepta", "emission.json", "source-lock.json")
ORIGINAL = "tools/current_runtime/f64_clone_autograd_v1/compose.py"
ORIGINAL_PIN = dict(bytes=12496, sha256="6e6d74e2c9ea6191e0d9f26064ade92c9f5d1e5ea422a2e0c94adb9f3f049801")
DSL = "tools/current_runtime/f64_unary_autograd_v1/emit.py"
CHECKER = "tools/current_runtime/f64_autograd_retained_v1/source-checker.py"
BLOCKS = "tools/current_runtime/f64_autograd_retained_v1/compose.py"
ROUTES = "tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py"
READONLY = "tools/current_runtime/rankn_readonly_validation_v1/compose.py"
CONTRACT = "tests/common2019_original35_v1/source-contract.json"


def previous(repository):
    path = Path(repository) / ORIGINAL
    raw = path.read_bytes()
    import hashlib
    if dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) != ORIGINAL_PIN:
        raise ValueError("whole fixed original complete source reader")
    spec = importlib.util.spec_from_file_location("f64chain_original_complete_source_reader", path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    if path.read_bytes() != raw:
        raise ValueError("complete old reader unchanged on import")
    return value


def source_paths(repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    base = previous(root)
    lock = json.loads(base.read(HERE / "source-lock.json"))
    return tuple(sorted([*(HERE / name for name in OWN),
                         *(root / name for name in lock["producer_files"])]))


def inverse(source, lock, base):
    bodies = base.functions(source)
    suffix = b"".join(bodies[name] for name in lock["added_functions"])
    base.need(source.endswith(suffix), "complete ordered added suffix")
    recovered = source[:-len(suffix)]
    for name in reversed(lock["changed_functions"]):
        alias = PREFIX + "previous_" + name
        old = bodies[alias].replace(("fn " + alias + "(").encode(), ("fn " + name + "(").encode(), 1)
        base.need(base.identity(old) == lock["original_bodies"][name],
                  "whole original declaration-only alias: " + name)
        base.need(recovered.count(bodies[name]) == 1, "one complete native inverse site")
        recovered = recovered.replace(bodies[name], old, 1)
    base.need(base.identity(recovered) == lock["parent_source"]
              and base.identity(recovered)["sha256"] == PARENT,
              "all 8974063 original parent bytes restored")
    return recovered


def callgraph(bodies, original_externals, base):
    edges = {name:set(x.decode() for x in re.findall(rb'"function":"([^"]+)"', body))
             for name,body in bodies.items()}
    external = {child for children in edges.values() for child in children if child not in bodies}
    base.need(external == original_externals, "exact complete original linked external callees")
    state = {}
    def visit(name):
        if state.get(name) == 1:
            raise ValueError("native callgraph cycle: " + name)
        if state.get(name) == 2:
            return
        state[name] = 1
        for child in sorted(edges[name]):
            if child in bodies:
                visit(child)
        state[name] = 2
    for name in sorted(edges):
        visit(name)
    return dict(functions=len(bodies), direct_call_edges=sum(map(len,edges.values())),
                complete_callgraph_acyclic=True,
                unchanged_linked_external_callees=sorted(external))


def check(parent, source, kernels, lock, base, h, blocks, routing, readonly, contract):
    need, identity = base.need, base.identity
    old, new, authored = map(base.functions, (parent, source, kernels))
    need(len(old) == 2725 and len(new) == 2733 == lock["functions"],
         "entire exact parent/successor populations")
    need(set(new) == set(old) | set(lock["added_functions"]), "all eight disjoint additions")
    changed = [name for name in old if old[name] != new[name]]
    need(set(changed) == set(lock["changed_functions"]) and len(changed) == 5,
         "only five complete declared replacement bodies")
    need(set(authored) == set(changed) | set(lock["added_functions"])
         and all(new[name] == body for name,body in authored.items()),
         "all thirteen authored complete bodies unchanged")
    need(inverse(source, lock, base) == parent, "complete exact parent inverse")
    need(identity(source) == lock["source"] and identity(kernels) == lock["kernels"],
         "complete final source/kernel identity")
    actual = base.closure(new, list(authored))
    need(actual == lock["actual_dependency_closure"],
         "entire actual transitive call closure, including unchanged old callees")
    blocks.validate_blocks(h, authored, new)
    signatures = {}
    for name,body in new.items():
        arguments = re.match(rb"^fn [^(]+\(([^)]*)\)", body)[1]
        signatures[name] = len(arguments.split(b",")) if arguments else 0
    calls = 0
    for name,body in authored.items():
        for arguments,callee in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}', body):
            arity = len(arguments.split(b",")) if arguments else 0
            need(arity == signatures[callee.decode()], "entire exact call ABI: " + name)
            calls += 1
    graph = callgraph(new, h.external(old), base)
    need(h.external(old) == h.external(new), "no new external native dependency")
    before_routes, after_routes = routing.partition(old), routing.partition(new)
    need(before_routes == after_routes, "entire original u64 command partition unchanged")
    commands = {name:identity(body) for name,body in old.items()
                if name == "command" or name.endswith("_command")}
    need(all(new[name] == old[name] for name in commands),
         "every entire old command handler remains byte-identical")
    protected = ("f64ad_seed", "f64ad_empty_like", "f64ad_accumulate", "f64ad_assign",
                 "f64ad_vjp_word", "record", "record_body", "graph_node_release", "graph_collect_since",
                 "tensor_row_release", "f64ad_node_valid", "f64ad_chain_check", "f64ad_step", "f64ad_backward",
                 "f64clone_gradient_copy", "f64clone_leaf_valid")
    need(all(new[name] == old[name] for name in protected),
         "all previous seed/arithmetic/identity-copy/ownership/chain-step bodies unchanged")
    u = types.SimpleNamespace(need=need)
    original_readonly = readonly.readonly_closures(old, contract, u)
    successor_readonly = readonly.readonly_closures(new, contract, u)
    need(original_readonly == successor_readonly, "all original read-only closures unchanged")
    allow = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    extra = readonly.readonly_closures(new, {"readonly_closures": {
        name:{"opcodes":allow} for name in (PREFIX+"link_valid", PREFIX+"chain_leaf", PREFIX+"parent_valid",
                                           "f64clone_copy_valid", "f64ad_node_valid")}}, u)
    # The only change to the already qualified strict opcode18 CFG is its
    # selected predicate's complete symbol. All nonselected blocks are exact.
    restored_argument = new["command_argument"].replace(
        ('{"function":"'+PREFIX+'parent_valid"}').encode(),
        b'{"function":"f64clone_leaf_valid"}', 1)
    need(restored_argument == old["command_argument"], "strict selected-only dispatcher CFG inverse")
    return dict(complete_parent_inverse=True, complete_original_aliases=True,
        changed_functions=changed, added_functions=lock["added_functions"],
        entire_dependency_closure=actual, complete_callgraph=graph,
        entire_original_u64_routes=after_routes, all_original_complete_command_handlers=commands,
        original_readonly_closures=successor_readonly, new_readonly_closures=extra,
        complete_authored_call_ABIs=calls, complete_authored_functions=len(authored),
        all_protected_bodies={name:identity(new[name]) for name in protected},
        strict_F64_opcode18_selected_CFG_preserved=True,
        no_new_descriptor_fields=True, no_new_external_dependencies=True)


def compose_bytes(parent, repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    base = previous(root)
    captured = {}
    def capture(path, pin=None):
        path = Path(path).absolute()
        raw = base.read(path, pin)
        base.need(captured.setdefault(str(path),raw) == raw, "one stable whole input")
        return raw
    lock = json.loads(capture(HERE / "source-lock.json"))
    base.need(lock["schema"] == "heptatorch.f64-clone-chain.source-lock.v1",
              "one explicit fixed source-only chain contract")
    base.need(base.identity(parent) == lock["parent_source"]
              and base.identity(parent)["sha256"] == PARENT, "entire exact parent")
    for name in OWN:
        if name != "source-lock.json":
            capture(HERE / name)
    for name,pin in lock["producer_files"].items():
        capture(root/name,pin)
    base.need(base.identity(captured[str(HERE/"emit.py")]) == lock["emitter"],
              "entire actual fixed HIA emitter")
    emitter = base.module(HERE/"emit.py","f64clonechain_fixed_emitter")
    source,kernels,emission = emitter.generate(parent,root)
    base.need(kernels == captured[str(HERE/"kernels.hepta")]
              and emission == json.loads(captured[str(HERE/"emission.json")]),
              "all emitted bodies and original derivations fully regenerated")
    base.need(base.identity(captured[str(HERE/"emission.json")]) == lock["emission"],
              "entire fixed emission report")
    h = base.module(root/CHECKER,"f64chain_complete_original_checker")
    blocks = base.module(root/BLOCKS,"f64chain_complete_original_blocks")
    routing = base.module(root/ROUTES,"f64chain_complete_original_routes")
    readonly = base.module(root/READONLY,"f64chain_complete_original_readonly")
    contract = json.loads(captured[str(root/CONTRACT)])
    proof = check(parent,source,kernels,lock,base,h,blocks,routing,readonly,contract)
    bodies = base.functions(source);controls=[]
    changes = [
        ("remove-original-root-backward-alias", bodies[PREFIX+"previous_f64clone_root_backward"], b""),
        ("drop-strict-parent-order", bodies[PREFIX+"link_valid"],
         bodies[PREFIX+"link_valid"].replace(b"compare.lt(v220,fields_node)",b"compare.le(v220,fields_node)",1)),
        ("replace-held-seed-value-load", bodies["f64clone_gradient_copy"],
         bodies["f64clone_gradient_copy"].replace(b'"function":"tget"',b'"function":"taddr"',1)),
        ("replace-retained-accumulation", bodies["f64clone_root_backward"],
         bodies["f64clone_root_backward"].replace(b'"function":"f64ad_accumulate"',b'"function":"f64ad_assign"',1)),
    ]
    for name,before,after in changes:
        candidate = source.replace(before,after,1)
        base.need(candidate != source, "actual full source corruption")
        rebound = dict(lock,source=base.identity(candidate))
        try:
            check(parent,candidate,kernels,rebound,base,h,blocks,routing,readonly,contract)
        except (ValueError,KeyError) as exc:
            controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(exc),
                                 whole_candidate_source_identity_rebound=True))
        else:
            raise ValueError("invalid chain source accepted: "+name)
    base.need(all(base.read(path) == raw for path,raw in captured.items()),
              "all complete producer inputs unchanged")
    report = dict(schema="heptatorch.f64-clone-chain.source-admission.v1",
        status="PASS_COMPLETE_PARENT_INVERSE_AND_F64_CLONE_CHAIN_SOURCE_ONLY",
        source=base.identity(source),parent=base.identity(parent),functions=2733,proof=proof,
        private_corruption_controls=controls,
        inputs={path:base.identity(raw) for path,raw in captured.items()},
        all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,
        numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
    return source,report


def compose(parent_path, expected_parent_sha256=PARENT, repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    base = previous(root)
    base.need(expected_parent_sha256 == PARENT, "explicit exact strict2725 parent")
    parent_path = Path(parent_path).absolute()
    parent = base.read(parent_path)
    source,report = compose_bytes(parent,root)
    base.need(base.read(parent_path) == parent, "whole actual parent unchanged after composition")
    report["parent_input"] = dict(path=str(parent_path),**base.identity(parent))
    return source,report


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--expected-parent-sha256",default=PARENT)
    p.add_argument("--repository",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    source,report=compose(a.parent,a.expected_parent_sha256,a.repository)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions")}))
if __name__=="__main__":
    main()
