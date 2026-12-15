#!/usr/bin/env python3
"""Exact current2019 source paths for the seven unchanged legacy resource recipes.

The original800 source is a separately identified proof input. It is never
presented as the executable current2019 source. Conditional paths remain
conditional until the complete original Owner and resource cases execute.
"""
import hashlib
import json
from pathlib import Path
import re
import types

SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BASELINE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
OLD_HELPER = "4df494ba1d70cfb9c15899ab5818abc0f1bed9b2f1b3d471a77da7c10b60ca41"
R4 = "tests/wrapped_scalar_resource_review/portable07b"
BACKWARD = "tests/backward_private_cache_resource_review"
R3 = "tests/differentiable_view_preserve_resource_review"
CHANGED = {
    "binary_saved_get", "command_argument", "history_backward_root",
    "incoming_mark_preserve_targets", "public_node", "scalar_peek_public",
    "scalar_previous_incoming_mark_preserve_targets", "so_audit_records", "to_command",
}
GUARDS = {
    "incoming_mark_preserve_targets": "6e2f58898d8cb398354626a6a6492f7b30beffa4b66dbb5583946ed501d9a05e",
    "public_node": "8f772f092b35d098919dc3c430fcd77f237f88c3521c1c0f76320fd2e732798e",
    "scalar_peek_public": "7c67c68e667b862ef90762ebf6f2a3113352680db797e915df068a96662088f9",
    "binary_saved_get": "74c53c17a19b1bc85b5e13c093454dece2c25aa75270053909b03fd3e573b917",
    "history_backward_root": "15c2ae344f25f35a780739bd3882c4a211cb92007f32f401e7da31563d35dec0",
    "native_softmin_protocol_public_count": "c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621",
    "native_incoming_mark_merge_preserve_targets": "c87bf7b4533c62999c01eddf530658bccd5bfd72000cdc780ca7f0edab37af01",
    "native_f32_mul_same_shape_operand": "ae781bf4d23bb14dff6dff6f5fb43f31bd35bfed5fa762a0ea678cb355c621f8",
}
def need(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def calls(body): return re.findall(rb'\{"function":"([^"]+)"\}', body)
def functions(raw, count):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {m[1].decode():m[0] for m in matches}
    need(len(matches) == len(result) == len(re.findall(rb"^fn ",raw,re.M)) == count, "entire unique HIA function population")
    return result
def module(path, bind, pin=None):
    raw = bind(path, pin)
    mod = types.ModuleType("resource7_original800_explicit_source_proof")
    mod.__file__ = str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__)
    return mod
def rename(body, old, new):
    before = ("fn "+old+"(").encode();after = ("fn "+new+"(").encode()
    need(body.startswith(before) and body.count(before)==1, "one complete declaration-only inverse")
    return body.replace(before,after,1)
def replace(body, after, before, expected, label):
    need(after != before and body.count(after)==1, "one complete reviewed edit: "+label)
    restored = body.replace(after,before,1)
    need(restored==expected, "all remaining actual function bytes preserved: "+label)
    return dict(label=label,actual_sha256=sha(body),original_sha256=sha(expected),
                after_hex=after.hex(),before_hex=before.hex(),count=1,whole_body_inverse_exact=True)
def pure_boolean(fragment, operation):
    values={"v61":operation,"v62":44}
    for line in fragment.decode().splitlines():
        m=re.fullmatch(r'  (\w+):(u64|bool) = ([a-z.]+)\(([^)]*)\)(?: (\{.*\}))?',line)
        need(m is not None,"finite reviewed Boolean SSA grammar")
        name,kind,opcode,arguments,attribute=m.groups()
        args=[values[x] for x in arguments.split(",")] if arguments else []
        if opcode=="const": value=json.loads(attribute)["value"]
        elif opcode=="compare.eq": value=args[0]==args[1]
        elif opcode=="bool.or": value=bool(args[0] or args[1])
        else: raise ValueError("non-pure preserve guard instruction")
        values[name]=value
    return values["v63"]

def prove(source, bind, repository):
    repository=Path(repository).resolve()
    bind(Path(__file__).resolve())
    need(sha(source)==SOURCE,"actual complete2019 executable source identity")
    actual=functions(source,2019)
    baseline_raw=bind(repository/"tools/current_runtime/source/runtime.hepta",BASELINE)
    baseline=functions(baseline_raw,800)
    legacy=module(repository/"tools/current_runtime/fusion_resource_transition.py",bind,OLD_HELPER)
    baseline_proof=legacy.prove(baseline_raw,bind)
    need(baseline_proof["source_sha256"]==BASELINE and baseline_proof["functions"]==800
         and baseline_proof["historical_bodies_substituted_for_actual_bodies"] is False,
         "separately identified original800 proof")
    obligations={
        "r4":json.loads(bind(repository/R4/"source-obligations.json"))["functions"],
        "backward":json.loads(bind(repository/BACKWARD/"obligations.json"))["functions"],
        "r3":json.loads(bind(repository/R3/"oom-budget.json"))["source_sha256"],
    }
    names=sorted(set().union(*(set(v) for v in obligations.values())))
    need(len(names)==59 and {n for n in names if actual[n]!=baseline[n]}==CHANGED,
         "all59 original allocation obligations and the exact nine current changes")
    rows={n:dict(name=n,actual_sha256=sha(actual[n]),original800_sha256=sha(baseline[n]),
                 original_pins={g:p[n] for g,p in obligations.items() if n in p},
                 relation="byte-identical-to-original800" if actual[n]==baseline[n] else "explicit-current-source-route",
                 actual_body_substituted=False) for n in names}
    for n,pin in GUARDS.items(): need(sha(actual[n])==pin,"entire reviewed current guard: "+n)
    inverses={}
    for name,alias in (("binary_saved_get","softmin_output_previous_saved_get"),
                       ("history_backward_root","softmin_output_previous_backward_root"),
                       ("incoming_mark_preserve_targets","layout_previous_incoming_mark_preserve_targets")):
        need(rename(actual[alias],alias,name)==baseline[name],"complete retained original800 declaration inverse: "+name)
        inverses[name]=dict(alias=alias,alias_sha256=sha(actual[alias]),whole_declaration_inverse_exact=True)
    for name,alias,variable,prefix in (
        ("public_node","rankn_previous_public_node","v86","public_count"),
        ("scalar_peek_public","rankn_previous_scalar_peek_public","v84","peek_public_count")):
        normalized=rename(actual[alias],alias,name)
        added=('  '+prefix+':u64 = call('+variable+') {"function":"native_softmin_protocol_public_count"}\n').encode()
        need(normalized.count(added)==1,"one complete public count normalization")
        constant,result = ("v87","v88") if name=="public_node" else ("v85","v86")
        old_compare=('  '+constant+':u64 = const() {"value":1}\n  '+result+':bool = compare.ne('+variable+','+constant+')\n').encode()
        new_compare=added+('  '+constant+':u64 = const() {"value":0}\n  '+result+':bool = compare.eq('+prefix+','+constant+')\n').encode()
        need(normalized.count(new_compare)==1,"one complete count-to-zero guard")
        restored=normalized.replace(new_compare,old_compare,1)
        need(restored==baseline[name],"whole public lookup body inverse")
        need(calls(actual[name])==[alias.encode(),b"dptr",b"getw"]+([b"terror"] if name=="public_node" else []),
             "rank guard has no allocation, release or mutation helper")
        inverses[name]=dict(alias=alias,alias_sha256=sha(actual[alias]),removed_hex=added.hex(),
                           compare_before_hex=old_compare.hex(),compare_after_hex=new_compare.hex(),
                           whole_body_inverse_exact=True,public_count_domain=[0,1],rank_domain=[0,4])
    before=b'  branch v141 b9(v72,v73,v76) b10(v72,v76,v141)\n'
    after=b'''  typed_detach_opcode:u64 = const() {"value":19}
  typed_detach_selected_opcode:bool = compare.eq(v73,typed_detach_opcode)
  typed_detach_selected_dtype:bool = bool.or(v123,v138)
  typed_detach_permitted:bool = bool.and(typed_detach_selected_opcode,typed_detach_selected_dtype)
  typed_detach_not_permitted:bool = bool.not(typed_detach_permitted)
  typed_detach_enforce:bool = bool.and(v141,typed_detach_not_permitted)
  branch typed_detach_enforce b9(v72,v73,v76) b10(v72,v76,typed_detach_enforce)
'''
    inverses["command_argument"]=replace(actual["command_argument"],after,before,baseline["command_argument"],"typed detach outside dtype0/1/2/3")
    inverses["to_command"]=replace(actual["to_command"],
        b'  rejected_half:bool = bool.and(v84,other_f64_command)\n  v85:bool = bool.or(rejected_f64,rejected_half)\n',
        b'  v85:bool = bool.or(rejected_f64,v84)\n',baseline["to_command"],"Half as_strided guard outside original owner dtypes")
    body=actual["so_audit_records"]
    start=body.index(b'  rn_geom_tag:u64 = const()')
    end=body.index(b'block b59(',start)
    old=b'''  v555:u64 = const() {"value":3}
  v556:bool = compare.gt(v554,v555)
  branch v556 b60(v542,v543,v544,v545,v556) b59(v542,v543,v544,v545)
'''
    inverses["so_audit_records"]=replace(body,body[start:end],old,baseline["so_audit_records"],"geometry Hold tag4 is absent from original Owner domain")
    marker=actual["scalar_previous_incoming_mark_preserve_targets"]
    first=marker.index(b'  elu_preserve_previous:bool = compare.eq(v61,v62)\n')
    last=marker.index(b'  branch v63 ',first)
    fragment=marker[first:last]
    inverses["scalar_previous_incoming_mark_preserve_targets"]=replace(
        marker,fragment,b'  v63:bool = compare.eq(v61,v62)\n',
        baseline["scalar_previous_incoming_mark_preserve_targets"],"only new graph-operation selections")
    boolean_domain={str(op):pure_boolean(fragment,op) for op in (0,3,44)}
    need(boolean_domain=={"0":False,"3":False,"44":True},"entire current preserve selection equals old on all original graph operations")
    need(set(calls(actual["native_incoming_mark_merge_preserve_targets"]))==
         {b"getw",b"putw",b"dptr",b"gradient_parent_count",b"gradient_parent_at",b"native_f32_mul_same_shape_operand",b"terror"},
         "new complete merge marker allocates no object or storage")
    need(set(calls(actual["native_f32_mul_same_shape_operand"]))==
         {b"dptr",b"getw",b"tensor_dtype",b"incoming_same_shape"},"new classification only reads node metadata")
    for n in ("gradient_parent_count","gradient_parent_at","graph_parent_at","graph_edge_enabled",
              "getw","putw","dptr","tensor_dtype","incoming_same_shape",
              "alloc","storage_capacity","so_extent_allocate","gradient_new","history_prepare_leaf",
              "gradient_workspace_size","descriptor_page"):
        need(actual[n]==baseline[n],"complete helper or allocation path remains byte-identical: "+n)
    owner=bind(repository/R4/"owner_view05.py","e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501")
    for predicate in (b'all(w(node, f) in (0, 1) for f in (32, 200, 240, 304, 360, 408))',
                      b'need(dtype in (0, 1, 2, 3), "dtype-code", node=i)',
                      b'row[4] in (0, 1, 2, 3)'):
        need(owner.count(predicate)==1,"unchanged complete original Owner enforces source guard domain")
    need(set(inverses)==CHANGED,"no changed allocation obligation omitted")
    for n in CHANGED: rows[n]["inverse"]=inverses[n]
    return dict(schema="heptatorch.common2019.originalresource7.actual-source-paths.v1",
        source_sha256=SOURCE,native_sha256=IMAGE,functions=2019,units=37,
        baseline800_source_sha256=BASELINE,baseline800_source_path=str(repository/"tools/current_runtime/source/runtime.hepta"),
        baseline800_is_separate_proof_input=True,baseline800_proof=baseline_proof,
        original_obligation_population=names,original_obligation_count=59,
        unchanged_obligation_count=50,changed_obligation_names=sorted(CHANGED),obligations=rows,
        guard_functions={n:sha(actual[n]) for n in GUARDS},preserve_guard_boolean_domain=boolean_domain,
        actual_graph_operation_domain=[0,3,44],actual_dtype_domain=[0,1,2,3],actual_rank_domain=[0,4],
        required_original_runtime_conditions=[
            "all full original84Q Owner predicates and every original allocation recipe",
            "all original requests exclude unary opcode3 and added opcodes115..119",
            "only live graph operations0,3,44; public count0/1; no geometry Hold4",
            "wrapped op3 has original rank0 dtype3 Saved right operand and only enabled left edge",
            "R3 nonempty op44 has one enabled parent and that target is already marked by the unchanged original marker"],
        historical_body_presented_as_current=False,resource_thresholds_modified=False,
        runtime_qualification_transferred=False,native_executed=False,Torch_executed=False)

def verify_observed_domain(snapshot):
    """Additional source-route eligibility; the full original Owner runs first."""
    need(isinstance(snapshot,dict) and isinstance(snapshot.get("nodes"),dict),
         "complete original Owner snapshot")
    operations=set();dtypes=set();ranks=set();live=0
    nodes=snapshot["nodes"]
    for key,node in nodes.items():
        need(len(node)==84,"entire original descriptor width")
        if not node[38]: continue
        live+=1;operations.add(node[5]);dtypes.add(node[72]);ranks.add(node[0])
        need(node[5] in (0,3,44),"finite original graph-operation route")
        need(node[72] in (0,1,2,3) and 0<=node[0]<=4 and node[25] in (0,1),
             "actual original dtype, rank and unencoded-public-count domain")
    tables=snapshot.get("tables",{})
    for row in tables.get("6",[]):
        if row[1]:need(row[4] in (0,1,2,3),"no live rankN geometry Hold")
    return dict(live_nodes=live,graph_operations=sorted(operations),dtypes=sorted(dtypes),ranks=sorted(ranks),
                original_full_owner_verified_first=True,original_snapshot_mutated=False)
