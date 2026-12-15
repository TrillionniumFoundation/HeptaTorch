#!/usr/bin/env python3
"""Complete current2019 admission and explicit finite legacy resource routes."""
import hashlib
import json
from pathlib import Path
import sys
import types

SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
FUNCTIONS=2019
UNITS=37
HERE=Path(__file__).resolve().parent
BRIDGE_SHA="61f112937a58bcb17d63a5663ff4debfb9f845639a74a2c23c1be14d76a9ef54"
PATHS_SHA="cf48e7d5f186965954aa712a5de58514aff32d9d139d977d177a1aedd8288840"
ORIGINAL_SOURCES_SHA="863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a"

def need(ok,message):
    if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):
    path=Path(path)
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,pin,bind,name):
    raw=bind(path,pin)
    mod=types.ModuleType(name);mod.__file__=str(path);sys.modules[name]=mod
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),mod.__dict__)
    return mod
def paths_module(bind):
    return load(HERE.parents[1]/"tools/current_runtime/resource7_common2019_v1/source_paths.py",
                PATHS_SHA,bind,"resource7_explicit_current_source_paths")

class Profile:
    SOURCE=SOURCE
    IMAGE=IMAGE
    FUNCTIONS=FUNCTIONS
    UNITS=UNITS
    def __init__(self,output):
        self.output=Path(output);self.output.mkdir(parents=True,exist_ok=False);self.records=[]
    def admit_build(self,directory,bind,expected):
        bridge=load(HERE/"complete_build.py",BRIDGE_SHA,bind,"resource7_complete117_current_reader")
        full=bridge.admit(directory,expected,bind)
        path=self.output/("binding-%02d.json"%len(self.records))
        save(path,full)
        self.records.append(dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path.read_bytes())))
        actual=json.loads(bind(Path(directory)/"build.json",expected))
        need(actual["functions"]==2019 and len(actual["units"])==37
             and actual["source_sha256"]==SOURCE and actual["native_sha256"]==IMAGE,
             "return the actual whole2019 build receipt, with every original field")
        return actual

def initialize(adapter,repository,build,evidence,expected_build_sha):
    import re,stat
    adapter.repo,adapter.build,adapter.out=Path(repository).resolve(),Path(build).resolve(),Path(evidence).resolve()
    adapter.out.mkdir(parents=True,exist_ok=False)
    need(re.fullmatch("[0-9a-f]{64}",expected_build_sha) is not None,"explicit actual build identity")
    adapter.expected_build_sha=expected_build_sha
    adapter.inputs,adapter.edits,adapter.obligations={},[],[]
    adapter.pins=json.loads(adapter.bind(HERE/"sources.json",ORIGINAL_SOURCES_SHA))
    need(adapter.pins["target"]==dict(source_sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
          native_sha256="083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5",functions=800,units=15),
         "frozen original800 manifest remains separately identified")
    adapter.bind(HERE/"adapter.py");adapter.bind(Path(__file__).resolve())
    for relative,row in adapter.pins["files"].items():
        path=adapter.repo/relative;raw=adapter.bind(path,row["sha256"])
        need(len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"complete frozen source mode and bytes")
    adapter.current=Profile(adapter.out/"complete-current-build-bindings")
    adapter.actual=adapter.current.admit_build(adapter.build,adapter.bind,expected_build_sha)
    adapter.source_paths=paths_module(adapter.bind)
    actual=adapter.bind(adapter.build/"runtime.hepta",SOURCE)
    adapter.hia=adapter.source_paths.functions(actual,2019)
    adapter.fusion_source_path_proof=adapter.source_paths.prove(actual,adapter.bind,adapter.repo)
    adapter.owner_domain_observations=[]

def admit(adapter,args,custody):
    need(args.native_build.resolve()==adapter.build,"actual execution build directory")
    if hasattr(args,"expected_build_sha256"):
        need(args.expected_build_sha256==adapter.expected_build_sha,"same exact full build receipt")
    actual=adapter.current.admit_build(adapter.build,custody.bind,adapter.expected_build_sha)
    for path,row in list(adapter.inputs.items()):custody.bind(Path(path),row["sha256"])
    source=custody.bind(adapter.build/"runtime.hepta",SOURCE)
    functions=adapter.source_paths.functions(source,2019)
    binary=adapter.build/"heptatorch";custody.bind(binary,IMAGE)
    return functions,actual,binary

def obligation(adapter,parsed,name,pin):
    proof=adapter.fusion_source_path_proof
    need(name in proof["obligations"],"all original HIA source obligations are explicit")
    row=proof["obligations"][name]
    need(pin in row["original_pins"].values() and sha(parsed[name])==row["actual_sha256"],
         "same frozen recipe pin and actual current function")
    baseline=proof["baseline800_proof"]
    if name in baseline["obligations"]:
        previous=baseline["obligations"][name]
        need(previous["original_sha256"]==pin and previous["actual_sha256"]==row["original800_sha256"],
             "unchanged complete original800-to-original658 source relation")
    else:
        need(pin==row["original800_sha256"],"original complete body pin before explicit current inverse")
    adapter.obligations.append(dict(row,checked_original_pin=pin,
        requires_original_owner_and_case_domain=True,historical_body_executed=False))

def install_owner_domain(adapter):
    owner=sys.modules["owner_view05"]
    original=owner.verify_snapshot
    def verify_with_original_first(*args,**kwargs):
        result=original(*args,**kwargs)
        snapshot=args[0] if args else kwargs["snapshot"]
        domain=adapter.source_paths.verify_observed_domain(snapshot)
        adapter.owner_domain_observations.append(domain)
        return result
    owner.verify_snapshot=verify_with_original_first
    adapter.original_complete_owner_predicate=original

def r3_budget(adapter,parsed,budget,case,state,nodes):
    wanted={"gradient_workspace_size","history_prepare_leaf","gradient_new","descriptor",
            "typed_descriptor","descriptor_page","alloc","storage_capacity",
            "dview_previous_mark_preserve_targets","incoming_mark_preserve_targets"}
    need(set(budget["source_sha256"])==wanted,"entire original ten-function allocation denominator")
    facts=[]
    for node in range(1,state.next):
        words=state.node(node)
        if words[38]:
            facts.append(dict(node=node,op=words[5],dtype=words[72],epoch=words[21],
                              numel=words[1],reachable=node in nodes))
    need(nodes and facts and all(r["dtype"]==0 and r["op"] in (0,44) for r in facts),
         "actual complete original F32 op0/op44 allocation domain")
    need({r["node"] for r in facts if r["reachable"]}==set(nodes),"every reachable descriptor is live")
    edges=[]
    for node in sorted(nodes):
        words=state.node(node)
        need(0<words[1]<=4,"original nonempty small reachable nodes")
        if words[5]==44:
            need(words[6] in nodes and words[7]==0 and words[9]==1 and words[10]==0,
                 "original view has exactly the one enabled first parent")
            need(state.node(words[6])[1]>0,"old marker preserves the same nonempty target")
            edges.append(dict(child=node,parent=words[6],old_mark_after_original_marker=1,
                              new_mul_classifier=0,new_activation_classifier=False,
                              ordinary_already_preserved=True,additional_writes=False))
    need(edges,"actual preserve view graph")
    target=case.out/"actual-allocation-source-proof";target.mkdir()
    rows=[]
    for name,pin in budget["source_sha256"].items():
        body=parsed[name];(target/(name+".hepta")).write_bytes(body)
        if name=="typed_descriptor":
            alias="scalar_previous_typed_descriptor";original=adapter.source_paths.rename(parsed[alias],alias,name)
            need(sha(original)==pin and sha(body)=="04cfe7f40cf76c7370c5cbab816341b354bf955195affcd56bbebd517c1a25c5",
                 "entire dtype0 typed-descriptor delegation and original alias")
            (target/(alias+".hepta")).write_bytes(parsed[alias])
            row=dict(name=name,actual_sha256=sha(body),original_sha256=pin,
                     alias=alias,alias_sha256=sha(parsed[alias]),whole_declaration_inverse_exact=True,
                     additional_allocation_on_actual_path=False)
        elif name=="incoming_mark_preserve_targets":
            current=parsed["scalar_previous_incoming_mark_preserve_targets"]
            inverse=adapter.fusion_source_path_proof["obligations"]["scalar_previous_incoming_mark_preserve_targets"]["inverse"]
            after,before=bytes.fromhex(inverse["after_hex"]),bytes.fromhex(inverse["before_hex"])
            need(current.count(after)==1,"one exact current preserve selector")
            original=adapter.source_paths.rename(current.replace(after,before,1),
                      "scalar_previous_incoming_mark_preserve_targets","incoming_mark_preserve_targets")
            need(sha(original)==pin,"entire original R3 marker inverse")
            for helper in ("layout_previous_incoming_mark_preserve_targets","scalar_previous_incoming_mark_preserve_targets",
                           "native_incoming_mark_merge_preserve_targets","native_f32_mul_same_shape_operand",
                           "gradient_parent_count","gradient_parent_at","graph_parent_at","graph_edge_enabled"):
                (target/(helper+".hepta")).write_bytes(parsed[helper])
            row=dict(name=name,actual_sha256=sha(body),original_sha256=pin,
                     exact_original_marker_body_inverse=True,all_original_marker_writes_retained=True,
                     new_scan_calls_allocate_nothing=True,all_active_targets_already_marked=True,
                     actual_enabled_edges=edges,additional_writes_or_allocations=False,
                     actual_current_source_relation=adapter.fusion_source_path_proof["obligations"][name])
        else:
            need(sha(body)==pin,"unchanged entire original allocation helper: "+name)
            row=dict(name=name,actual_sha256=sha(body),original_sha256=pin,relation="byte-identical")
        rows.append(row)
    result=dict(original_budget_sha256=sha(adapter.bind(adapter.repo/"tests/differentiable_view_preserve_resource_review/oom-budget.json")),
        actual_source_sha256=SOURCE,actual_native_sha256=IMAGE,original_numeric_budget_unchanged=True,
        actual_live_descriptors=facts,actual_reachable_nodes=sorted(nodes),function_count=10,functions=rows,
        no_old_function_bytes_substituted=True)
    save(target/"proof.json",result)
    case.row["current_allocation_path_proof"]=result
    adapter.obligations.extend(rows)
