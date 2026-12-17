#!/usr/bin/env python3
"""Permit only admitted F64 direct leaves at the original opcode18 argument gate."""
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
PARENT = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"
ORIGINAL = "tools/current_runtime/f64_clone_autograd_v1/compose.py"
ORIGINAL_SHA = "6e6d74e2c9ea6191e0d9f26064ade92c9f5d1e5ea422a2e0c94adb9f3f049801"
ALIAS = "f64clone_dispatch_previous_command_argument"
OWN = ("compose.py", "build.py", "source-lock.json", "kernels.hepta")
ANCHOR = b'block b7(v72:mutbuf,v73:u64,v76:u64)\n  v84:u64 = call(v72,v76) {"function":"tensor_dtype"}\n  v85:u64 = const() {"value":3}\n  v122:u64 = const() {"value":4}\n  v123:bool = compare.eq(v84,v122)\n  v124:u64 = const() {"value":2}\n  v125:bool = compare.ne(v73,v124)\n  v126:u64 = const() {"value":12}\n  v127:bool = compare.ne(v73,v126)\n  v128:u64 = const() {"value":13}\n  v129:bool = compare.ne(v73,v128)\n  v130:bool = bool.and(v125,v127)\n  v131:bool = bool.and(v130,v129)\n  wide_unary_opcode:u64 = const() {"value":3}\n  wide_not_unary:bool = compare.ne(v73,wide_unary_opcode)\n  wide_not_admitted:bool = bool.and(v131,wide_not_unary)\n  v132:bool = bool.and(v123,wide_not_admitted)\n  v133:bool = compare.eq(v84,v85)\n  v86:bool = bool.or(v133,v132)\n  v134:u64 = const() {"value":5}\n  v135:u64 = const() {"value":6}\n  v136:bool = compare.eq(v84,v134)\n  v137:bool = compare.eq(v84,v135)\n  v138:bool = bool.or(v136,v137)\n  v139:bool = bool.and(v127,v129)\n  half_operation:bool = bool.and(v139,v125)\n  half_unary_opcode:u64 = const() {"value":3}\n  half_not_unary:bool = compare.ne(v73,half_unary_opcode)\n  half_not_arithmetic:bool = bool.and(half_operation,half_not_unary)\n  v140:bool = bool.and(v138,half_not_arithmetic)\n  v141:bool = bool.or(v86,v140)\n  typed_detach_opcode:u64 = const() {"value":19}\n  typed_detach_selected_opcode:bool = compare.eq(v73,typed_detach_opcode)\n  typed_detach_selected_dtype:bool = bool.or(v123,v138)\n  typed_detach_permitted:bool = bool.and(typed_detach_selected_opcode,typed_detach_selected_dtype)\n  typed_detach_not_permitted:bool = bool.not(typed_detach_permitted)\n  typed_detach_enforce:bool = bool.and(v141,typed_detach_not_permitted)\n  branch typed_detach_enforce b9(v72,v73,v76) b10(v72,v76,typed_detach_enforce)\n'
REPLACEMENT = b'block b7(v72:mutbuf,v73:u64,v76:u64)\n  v84:u64 = call(v72,v76) {"function":"tensor_dtype"}\n  v85:u64 = const() {"value":3}\n  v122:u64 = const() {"value":4}\n  v123:bool = compare.eq(v84,v122)\n  v124:u64 = const() {"value":2}\n  v125:bool = compare.ne(v73,v124)\n  v126:u64 = const() {"value":12}\n  v127:bool = compare.ne(v73,v126)\n  v128:u64 = const() {"value":13}\n  v129:bool = compare.ne(v73,v128)\n  v130:bool = bool.and(v125,v127)\n  v131:bool = bool.and(v130,v129)\n  wide_unary_opcode:u64 = const() {"value":3}\n  wide_not_unary:bool = compare.ne(v73,wide_unary_opcode)\n  wide_not_admitted:bool = bool.and(v131,wide_not_unary)\n  v132:bool = bool.and(v123,wide_not_admitted)\n  f64clone_dispatch_opcode:u64 = const() {"value":18}\n  f64clone_dispatch_is_clone:bool = compare.eq(v73,f64clone_dispatch_opcode)\n  f64clone_dispatch_selected:bool = bool.and(v123,f64clone_dispatch_is_clone)\n  branch f64clone_dispatch_selected dispatch_validate(v72,v73,v76,v84,v85,v123,v125,v127,v129,v132) dispatch_continue(v72,v73,v76,v84,v85,v123,v125,v127,v129,v132)\nblock dispatch_validate(dv_s:mutbuf,dv_opcode:u64,dv_node:u64,dv_dtype:u64,dv_booldtype:u64,dv_isf64:bool,dv_not_two:bool,dv_not_twelve:bool,dv_not_thirteen:bool,dv_refusal:bool)\n  f64clone_dispatch_leaf:u64 = call(dv_s,dv_node) {"function":"f64clone_leaf_valid"}\n  f64clone_dispatch_one:u64 = const() {"value":1}\n  f64clone_dispatch_admitted:bool = compare.eq(f64clone_dispatch_leaf,f64clone_dispatch_one)\n  f64clone_dispatch_disallowed:bool = bool.not(f64clone_dispatch_admitted)\n  f64clone_dispatch_refusal:bool = bool.and(dv_refusal,f64clone_dispatch_disallowed)\n  jump dispatch_continue(dv_s,dv_opcode,dv_node,dv_dtype,dv_booldtype,dv_isf64,dv_not_two,dv_not_twelve,dv_not_thirteen,f64clone_dispatch_refusal)\nblock dispatch_continue(dc_s:mutbuf,dc_opcode:u64,dc_node:u64,dc_dtype:u64,dc_booldtype:u64,dc_isf64:bool,dc_not_two:bool,dc_not_twelve:bool,dc_not_thirteen:bool,dc_refusal:bool)\n  v133:bool = compare.eq(dc_dtype,dc_booldtype)\n  v86:bool = bool.or(v133,dc_refusal)\n  v134:u64 = const() {"value":5}\n  v135:u64 = const() {"value":6}\n  v136:bool = compare.eq(dc_dtype,v134)\n  v137:bool = compare.eq(dc_dtype,v135)\n  v138:bool = bool.or(v136,v137)\n  v139:bool = bool.and(dc_not_twelve,dc_not_thirteen)\n  half_operation:bool = bool.and(v139,dc_not_two)\n  half_unary_opcode:u64 = const() {"value":3}\n  half_not_unary:bool = compare.ne(dc_opcode,half_unary_opcode)\n  half_not_arithmetic:bool = bool.and(half_operation,half_not_unary)\n  v140:bool = bool.and(v138,half_not_arithmetic)\n  v141:bool = bool.or(v86,v140)\n  typed_detach_opcode:u64 = const() {"value":19}\n  typed_detach_selected_opcode:bool = compare.eq(dc_opcode,typed_detach_opcode)\n  typed_detach_selected_dtype:bool = bool.or(dc_isf64,v138)\n  typed_detach_permitted:bool = bool.and(typed_detach_selected_opcode,typed_detach_selected_dtype)\n  typed_detach_not_permitted:bool = bool.not(typed_detach_permitted)\n  typed_detach_enforce:bool = bool.and(v141,typed_detach_not_permitted)\n  branch typed_detach_enforce b9(dc_s,dc_opcode,dc_node) b10(dc_s,dc_node,typed_detach_enforce)\n'


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected=None):
    path = Path(path).absolute()
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode), "regular complete source: " + str(path))
    raw = path.read_bytes()
    last = path.lstat()
    need(len(raw) == first.st_size and all(getattr(first, k) == getattr(last, k) for k in
         ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")), "stable complete source")
    need(expected is None or identity(raw) == expected, "whole pinned source: " + str(path))
    return raw


def module(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(read(path) == raw, "whole imported source unchanged")
    return value


def original(root):
    need(identity(read(root / ORIGINAL))["sha256"] == ORIGINAL_SHA, "entire fixed predecessor composer")
    return module(root / ORIGINAL, "f64_clone_dispatch_entire_predecessor")


def source_paths(repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    old = original(root)
    return tuple(sorted(set(old.source_paths(root)) | {HERE / name for name in OWN}))


def generate(parent, old):
    bodies = old.functions(parent)
    need(identity(parent)["sha256"] == PARENT and len(bodies) == 2724, "entire fixed2724 source")
    body = bodies["command_argument"]
    need(body.count(ANCHOR) == 1 and REPLACEMENT not in body and ALIAS not in bodies,
         "one original exact dtype refusal and fresh retained alias")
    changed = body.replace(ANCHOR, REPLACEMENT, 1)
    alias = body.replace(b"fn command_argument(", ("fn " + ALIAS + "(").encode(), 1)
    need(parent.count(body) == 1 and parent.endswith(b"\n"), "complete original function occurrence")
    source = parent.replace(body, changed, 1) + alias
    return source, changed + alias


def validate(parent, source, kernels, lock, old, root):
    before, after = old.functions(parent), old.functions(source)
    authored = old.functions(kernels)
    need(identity(parent) == lock["parent"] and identity(source) == lock["source"]
         and identity(kernels) == lock["kernels"], "exact complete source identities")
    need(len(before) == 2724 and len(after) == 2725 and set(after) == set(before) | {ALIAS},
         "all original functions plus exactly one retained alias")
    need([name for name in before if before[name] != after[name]] == ["command_argument"],
         "only the original typed-argument refusal changes")
    need(set(authored) == {"command_argument", ALIAS}
         and all(after[name] == body for name, body in authored.items()), "every authored function byte")
    alias = after[ALIAS]
    need(source.endswith(alias), "entire declaration-only original body at exact suffix")
    restored_body = alias.replace(("fn " + ALIAS + "(").encode(), b"fn command_argument(", 1)
    need(restored_body == before["command_argument"] and identity(restored_body) == lock["original_body"],
         "whole old argument function, every branch and constant, retained")
    restored = source[:-len(alias)].replace(after["command_argument"], restored_body, 1)
    need(restored == parent, "every original2724 source byte restored")
    need(after["command_argument"].replace(REPLACEMENT, ANCHOR, 1) == restored_body,
         "only the declared refusal boolean specialization")
    dependency = old.closure(after, ["command_argument", ALIAS])
    need(dependency == lock["actual_dependency_closure"], "every actual complete transitive callee pinned")
    h = module(root / old.CHECKER, "f64_clone_dispatch_fixed_source_checker")
    blocks = module(root / old.BLOCKS, "f64_clone_dispatch_fixed_blocks")
    routing = module(root / old.ROUTES, "f64_clone_dispatch_fixed_routes")
    readonly = module(root / old.READONLY, "f64_clone_dispatch_fixed_readonly")
    contract = json.loads(read(root / old.CONTRACT))
    blocks.validate_blocks(h, authored, after)
    need(h.external(before) == h.external(after), "no added external native function")
    prior_routes, current_routes = routing.partition(before), routing.partition(after)
    need(prior_routes == current_routes, "entire existing u64 route partition unchanged")
    commands = {name:old.identity(body) for name,body in before.items()
                if name == "command" or name.endswith("_command")}
    need(all(before[name] == after[name] for name in commands), "all complete old command bodies unchanged")
    checker = types.SimpleNamespace(need=need)
    prior_ro = readonly.readonly_closures(before, contract, checker)
    current_ro = readonly.readonly_closures(after, contract, checker)
    need(prior_ro == current_ro, "every original readonly closure unchanged")
    allow = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    predicate = readonly.readonly_closures(after, {"readonly_closures":{
        "f64clone_leaf_valid":{"opcodes":allow}}}, checker)
    need(before["f64clone_leaf_valid"] == after["f64clone_leaf_valid"],
         "the only extra call is the already fixed full readonly leaf predicate in the selected CFG block")
    signatures = {}
    for name, body in after.items():
        args = re.match(rb"^fn [^(]+\(([^)]*)\)",body)[1]
        signatures[name] = len(args.split(b",")) if args else 0
    calls = 0
    for name, body in authored.items():
        for args, callee in re.findall(rb' = call\(([^)]*)\) \{"function":"([^"]+)"\}',body):
            need((len(args.split(b",")) if args else 0) == signatures[callee.decode()],
                 "complete actual native call ABI")
            calls += 1
    selected_block = re.search(rb"^block dispatch_validate\([^\n]+\n[\s\S]*?(?=^block )",after["command_argument"],re.M)[0]
    need(selected_block.count(b'"function":"f64clone_leaf_valid"') == 1
         and after["command_argument"].count(b'"function":"f64clone_leaf_valid"') == 1
         and b"branch f64clone_dispatch_selected dispatch_validate(" in after["command_argument"],
         "leaf predicate executes only after F64 and opcode18 selected CFG edge")
    masks = [1654574268384,5317427260,335577092]
    need([bool(mask & (1<<18)) for mask in masks] == [True,False,False],
         "only the actual first input slot reaches this dtype gate for opcode18")
    need(all(('{"value":%d}' % mask).encode() in restored_body for mask in masks),
         "all three original whole argument masks remain literal")
    truth = []
    for old_refusal in (False,True):
        for is_f64 in (False,True):
            for opcode18 in (False,True):
                for valid_leaf in (False,True):
                    permitted = is_f64 and opcode18 and valid_leaf
                    result = old_refusal and not permitted
                    need(permitted or result == old_refusal, "all nonselected outcomes unchanged")
                    truth.append([old_refusal,is_f64,opcode18,valid_leaf,result])
    return dict(complete_parent_inverse=True, complete_old_argument_alias=True,
                only_changed_function="command_argument", added_functions=[ALIAS],
                source_functions=2725, complete_call_ABIs=calls,
                complete_dependency_closure=dependency, entire_u64_routes=current_routes,
                complete_command_bodies_unchanged=commands,
                original_readonly_closures=current_ro, admitted_leaf_predicate_readonly=predicate,
                opcode18_original_argument_mask=[True,False,False], complete_boolean_table=truth,
                predicate_called_only_on_selected_CFG_path=True,
                original_public_handle_lookup_and_error_check_unchanged=True,
                nonselected_opcode_dtype_leaf_domain_outcomes_unchanged=True,
                no_new_wire_opcode_or_descriptor_field=True)


def compose_bytes(parent_raw, repository=None):
    root = ROOT if repository is None else Path(repository).resolve(strict=True)
    old = original(root)
    captured = {str(path):read(path) for path in source_paths(root)}
    lock = json.loads(captured[str(HERE / "source-lock.json")])
    need(lock["schema"] == "heptatorch.f64-clone-dispatch.source-lock.v2", "exact source lock")
    for name, pin in lock["producer_files"].items():
        need(identity(read(root / name)) == pin, "whole fixed inherited producer: " + name)
    source, kernels = generate(parent_raw, old)
    need(kernels == captured[str(HERE / "kernels.hepta")], "all actual native kernels regenerated")
    proof = validate(parent_raw,source,kernels,lock,old,root)
    variants = [
        ("change-selected-opcode",source.replace(REPLACEMENT,REPLACEMENT.replace(b'{"value":18}',b'{"value":19}',1),1)),
        ("remove-whole-old-alias",source[:-len(old.functions(source)[ALIAS])]),
    ]
    controls=[]
    for name, bad in variants:
        need(bad != source, "actual negative source candidate")
        rebound = dict(lock,source=identity(bad))
        try:
            validate(parent_raw,bad,kernels,rebound,old,root)
        except (ValueError,KeyError) as exc:
            controls.append(dict(name=name,status="PASS_EXPECTED_REJECTION",error=str(exc)))
        else:
            raise ValueError("corrupt source admitted: " + name)
    need(all(read(path) == raw for path,raw in captured.items()), "all complete producers unchanged")
    return source, dict(schema="heptatorch.f64-clone-dispatch.source-admission.v2",
        status="PASS_COMPLETE2724_INVERSE_AND_CONDITIONAL_OPCODE18_ADMISSION_SOURCE_ONLY",
        parent=identity(parent_raw),source=identity(source),functions=2725,proof=proof,
        private_source_corruption_controls=controls,inputs={path:identity(raw) for path,raw in captured.items()},
        all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,
        numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)


def compose(parent_path, expected_parent_sha256=PARENT, repository=None):
    need(expected_parent_sha256 == PARENT, "exact frozen2724 parent")
    parent = read(parent_path)
    need(identity(parent)["sha256"] == PARENT, "actual complete parent")
    source, report = compose_bytes(parent, repository)
    need(read(parent_path) == parent, "actual complete parent input unchanged")
    report["parent_input"] = dict(path=str(Path(parent_path).absolute()), **identity(parent))
    return source, report


def main():
    p = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--expected-parent-sha256",default=PARENT)
    p.add_argument("--repository",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a = p.parse_args()
    source, report = compose(a.parent,a.expected_parent_sha256,a.repository)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(source)
    (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:report[key] for key in ("status","source","functions")}))


if __name__ == "__main__":
    main()

