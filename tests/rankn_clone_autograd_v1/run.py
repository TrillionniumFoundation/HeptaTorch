#!/usr/bin/env python3
"""Actual native clone, gradient, ownership, lifetime and rollback differentials."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import struct
import time
import traceback
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    if path.read_bytes()!=raw: raise ValueError("whole dependency unchanged during import")
    return value

s=load(HERE.parent/"rankn_expand_v1/run.py","clone_whole_transport")
observer=load(HERE/"observer.py","clone_whole_owner")
cases=load(HERE/"cases.py","clone_fixed_cases")
reference=load(HERE/"reference.py","clone_actual_reader")
binder=load(HERE/"binding.py","clone_complete_build")
cas_module=load(HERE.parent/"rankn_views/owner_cas.py","clone_lossless_owner_cas")
mutation_reference=load(HERE/"mutation_reference.py","clone_actual_mutation_reader")
OPCODE=60020
BAD=(OPCODE,2,0,0,0,0,0,0)
BATCH=8

def command(action,handle=0,arg4=0,arg5=0):
    return (OPCODE,1,action,handle,arg4,arg5,0,0)

def view_command(handle,geometry):
    words=[0,len(geometry["shape"]),geometry["offset"],geometry["storage_elements"],*geometry["shape"],*geometry["strides"]]
    raw=struct.pack("<"+"Q"*len(words),*words)
    return (60016,1,1,handle,s.wire.Payload(raw),len(raw),0,0)

class Runner(s.Runner):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self.states=(self.output/"states.jsonl").open("x")
    def memory(self,label):
        return observer.Memory(self.owner(label)["bytes"])
    def finish(self):
        self.states.close();super().finish()

def read_reference(path):
    rows=cases.cases();fixed=json.loads((HERE/"inputs-lock.json").read_bytes())
    s.need(cases.digest(rows)==fixed["cases_sha256"],"entire predeclared population")
    report=json.loads((path/"report.json").read_bytes());process=json.loads((path/"process.json").read_bytes())
    s.need(report["status"]=="PASS_ACTUAL_PINNED_TORCH_REFERENCE" and report["cases"]==260
           and report["calls"]==1764 and report["clone_calls"]==260
           and report["backward_success"]==1040 and report["backward_errors"]==0,"whole actual Torch population")
    s.need(report["torch_version"]=="2.15.0+cpu" and report["cpu_capability"]=="AVX2"
           and report["loaded_members_before"]==report["loaded_members_after"]
           and report["source_files"]==reference.inventory() and report["cases_sha256"]==cases.digest(rows),
           "pinned actual Torch and complete producer identities")
    s.need(process["exit_code"]==0 and process["stdout_EOF"] and process["stderr_EOF"]
           and process["source_files_before"]==process["source_files_after"]==report["source_files"],"complete actual process")
    for name in ("stdout","stderr"):
        s.need(reference.file_hash(path/(name+".txt"))==process[name+"_sha256"],"whole actual process stream")
    s.need(reference.file_hash(path/"observations.jsonl.gz")==report["observations_sha256"],"all actual observations")
    with gzip.open(path/"observations.jsonl.gz","rt") as stream: observed=[json.loads(line) for line in stream]
    s.need(len(observed)==len(rows),"one whole actual observation per fixture")
    for row,actual in zip(rows,observed):
        s.need(actual["id"]==row["id"] and actual["recipe_sha256"]==cases.digest(row)
               and actual["actual_torch_executed"] and len(actual["backward"])==4
               and all(step["status"]=="success" for step in actual["backward"]),"actual successful clone/backward fixture")
    return rows,observed,report

def actual_state(actual,path):
    for key in path: actual=actual[key]
    return actual

def checked(run,row,actual,path,leaf,views,copied,seed,owned,public,label):
    state=run.owner(label)
    value=observer.Memory(state["bytes"]).state(leaf,views,copied,seed,owned,public)
    differences=observer.compare_state(value,actual_state(actual,path),label)
    s.need(not differences,(row["id"],"complete actual Torch state differential",differences))
    event=dict(id=row["id"],actual_path=path,label=label,owner_sha256=s.sha(state["bytes"]),owner_bytes=len(state["bytes"]),
        leaf=leaf,views=list(views),copied=copied,seed=seed,owned=list(owned),public=list(public),state_sha256=cases.digest(value))
    run.states.write(json.dumps(event,sort_keys=True)+"\n");run.states.flush()
    return value

def check_wire(value,query,data):
    meta=value["native_identity"]
    words=(1,0,len(value["shape"]),value["numel"],value["offset"],value["storage_bytes"]//4,
        value["identity"]["storage_impl"],meta["version_handle"],value["version"],
        int(value["identity"]["requires_grad"]),int(value["identity"]["is_view"]),int(value["identity"]["is_view"]),
        meta["geometry_hold"],meta["geometry_bytes"],*value["shape"],*value["strides"])
    s.need(s.query_words(query)==words and query["value"]==data["value"]==0
           and data["payload"].hex()==value["logical_hex"],"all public metadata and bytes equal independent Owner decoding")

def execute_step(run,row,actual,index,leaf,views,copied,seed,owned):
    stage=row["id"]+":backward"+str(index)
    before=checked(run,row,actual,["backward",index,"before"],leaf,views,copied,seed,owned,owned,stage+":before")
    operation=command(2,copied,seed,int(row["retain_graph"][index]))
    run.call([operation,BAD],stage+":prefix-rollback",status=7)
    reply=run.call([operation],stage)[0]
    s.need(reply["value"]==1 and not reply["payload"],"native explicit-seed backward completed")
    after=checked(run,row,actual,["backward",index,"after"],leaf,views,copied,seed,owned,owned,stage+":after")
    if before["leaf_gradient"] is not None:
        for key in ("tensor_impl","storage_impl"):
            s.need(before["leaf_gradient"]["identity"][key]==after["leaf_gradient"]["identity"][key],"native accumulation preserves gradient identity")
            s.need(actual["backward"][index]["before"]["leaf_gradient"]["identity"][key]
                   ==actual["backward"][index]["after"]["leaf_gradient"]["identity"][key],"same actual Torch identity relation")
    acquired=run.call([command(3,leaf),command(5,s.wire.reference(1)),command(6,s.wire.reference(1))],stage+":get-gradient")
    gradient=acquired[0]["value"];check_wire(after["leaf_gradient"],acquired[1],acquired[2])
    memory=run.memory(stage+":public-gradient")
    memory.population([*owned,gradient],[*owned,gradient],include_gradients=True)
    s.need(memory.tensor(gradient)["node"]==after["leaf_gradient"]["native_identity"]["node"],"published exact bound gradient")
    run.call([command(7,gradient)],stage+":release-gradient-public")
    if index==row["clear_after"]:
        run.call([command(4,leaf),BAD],stage+":clear-prefix-rollback",status=7)
        run.call([command(4,leaf)],stage+":clear")
        checked(run,row,actual,["backward",index,"after_clear"],leaf,views,copied,seed,owned,owned,stage+":after-clear")

def execute(run,row,actual):
    label=row["id"]
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],label+":leaf")[0]["value"]
    seeds=[r["value"] for r in run.call([s.create(seed) for seed in row["seeds"]],label+":seeds")]
    owned=[leaf,*seeds];views=[]
    checked(run,row,actual,["initial"],leaf,views,None,None,owned,owned,label+":initial")
    memory=run.memory(label+":seed-originals");seed_before=[memory.snapshot(seed,leaf) for seed in seeds]
    for index,geometry in enumerate(row["views"]):
        parent=views[-1] if views else leaf
        view=run.call([view_command(parent,geometry)],label+":view"+str(index))[0]["value"]
        views.append(view);owned.append(view)
        checked(run,row,actual,["constructions",index],leaf,views,None,None,owned,owned,label+":view-state"+str(index))
    operation=command(1,views[-1] if views else leaf,row["format"])
    run.call([operation,BAD],label+":copy-prefix-rollback",status=7)
    replies=run.call([operation,command(5,s.wire.reference(1)),command(6,s.wire.reference(1))],label+":copy")
    copied=replies[0]["value"];s.need(copied not in owned and not replies[0]["payload"],"fresh public copy descriptor")
    owned.append(copied)
    made=checked(run,row,actual,["after_construct"],leaf,views,copied,None,owned,owned,label+":copy-state")
    check_wire(made["copy"],replies[1],replies[2])
    for index,seed in enumerate(seeds): execute_step(run,row,actual,index,leaf,views,copied,seed,owned)
    checked(run,row,actual,["final"],leaf,views,copied,None,owned,owned,label+":final")
    memory=run.memory(label+":seed-final")
    s.need([memory.snapshot(seed,leaf) for seed in seeds]==seed_before,"all original seed bytes, identities and Version unchanged")
    run.call([command(4,leaf),command(7,copied),*[command(7,v) for v in reversed(views)],command(7,leaf),
              *[command(7,seed) for seed in seeds]],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    run.call([command(5,copied)],label+":stale-copy",status=1)
    return dict(id=label,status="PASS",clone_calls=1,view_calls=len(views),backward_calls=4,gradient_clears=1,
                prefix_rollbacks=6,stale_refusals=1,all_owners_reclaimed=True)

def controls(run,row):
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],"controls:leaf")[0]["value"]
    seed=run.call([s.create(row["seeds"][0])],"controls:seed")[0]["value"]
    controls=[]
    for field,values in ((1,(0,2)),(2,(0,8)),(4,(2,(1<<64)-1)),(5,(1,)),(6,(1,)),(7,(1,))):
        for value in values:
            bad=list(command(1,0));bad[field]=value
            controls.append((f"malformed-field{field}-{value}",bad,7))
    controls.extend([( "missing-source",command(1,0),1),("forward-reference",command(1,s.wire.reference(1)),1)])
    for label,op,status in controls: run.call([op],"controls:"+label,status=status)
    copied=run.call([command(1,leaf)],"controls:copy")[0]["value"]
    refused=[("copy-to-copy",command(1,copied),7),("seed-as-source",command(1,seed),7),
        ("leaf-as-output",command(2,leaf,seed),7),("grad-seed",command(2,copied,leaf),2),
        ("missing-seed",command(2,copied,0),1),("nonleaf-grad-get",command(3,copied),7),
        ("nonleaf-grad-clear",command(4,copied),7),("retain2-before-handle",command(2,0,0,2),7)]
    for label,op,status in refused: run.call([op],"controls:"+label,status=status)
    nan=dict(row["seeds"][0]);nan["physical_hex"]="3412807f"*nan["storage_elements"]
    bad_seed=run.call([s.create(nan)],"controls:nonfinite-seed")[0]["value"]
    run.call([command(2,copied,bad_seed)],"controls:nonfinite-refusal",status=7)
    run.call([command(7,leaf),command(1,leaf)],"controls:release-prefix-rollback",status=1)
    run.call([command(1,leaf),(65535,)],"controls:unknown-prefix-rollback",status=4)
    extra=[];extra_controls=0
    for dtype,width in ((1,1),(2,8),(4,8),(5,2),(6,2)):
        recipe=dict(row["leaf"],dtype=dtype,physical_hex="00"*(row["leaf"]["storage_elements"]*width))
        handle=run.call([s.create(recipe)],"controls:other-dtype-create"+str(dtype))[0]["value"];extra.append(handle)
        run.call([command(1,handle)],"controls:other-dtype-refusal"+str(dtype),status=7);extra_controls+=1
    low=dict(row["leaf"],shape=[1,1,3,4],strides=[12,12,4,1])
    handle=run.call([s.create(low),(202,1,1,s.wire.reference(1))],"controls:rank4-existing-ad-leaf")[0]["value"];extra.append(handle)
    run.call([command(1,handle)],"controls:rank4-outside-high-rank-entry",status=7);extra_controls+=1
    wrong=cases.tensor([1,1,1,2,2],[4,4,4,2,1],0,4,finite=True)
    handle=run.call([s.create(wrong)],"controls:wrong-shape-seed")[0]["value"];extra.append(handle)
    run.call([command(2,copied,handle)],"controls:wrong-shape",status=2);extra_controls+=1
    wrong=cases.tensor(row["seeds"][0]["shape"],[12,12,12,1,3],0,12,finite=True)
    handle=run.call([s.create(wrong)],"controls:noncontiguous-seed")[0]["value"];extra.append(handle)
    run.call([command(2,copied,handle)],"controls:seed-layout-outside-boundary",status=2);extra_controls+=1
    for opcode,op in ((185,(185,1,1,leaf,0,0,0,0)),(60018,(60018,1,1,leaf,0,0,0,0))):
        run.call([op],"controls:inherited-noad-entry"+str(opcode),status=7);extra_controls+=1
    run.call([(147,1,5,handle) for handle in extra],"controls:release-boundary-inputs")
    run.call([command(7,copied),command(7,leaf),command(7,seed),command(7,bad_seed)],"controls:release-all")
    run.memory("controls:reclaimed").population([],[])
    return dict(protocol_refusals=len(controls)+len(refused)+3+extra_controls,copy_to_copy_refused=True,
        inherited_noad_admission_preserved=True,dtype_rank_shape_seed_layout_boundaries=True,all_owners_reclaimed=True)

def lifetime_two_copies(run,row,actual,reverse):
    label="lifetime:two-copies-"+str(int(reverse))
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],label+":leaf")[0]["value"]
    seeds=[r["value"] for r in run.call([s.create(seed) for seed in row["seeds"][:2]],label+":seeds")]
    copies=[r["value"] for r in run.call([command(1,leaf,row["format"]),command(1,leaf,row["format"])],label+":copies")]
    owned=[leaf,*seeds,*copies];public=list(owned)
    memory=run.memory(label+":all-live");memory.population(owned,public)
    s.need(memory.tensor(leaf)["graph_references"]==2 and memory.tensor(leaf)["view_children"]==0,
           "two enabled clone edges without invented view-root holds")
    run.call([command(7,leaf)],label+":release-public-leaf");public.remove(leaf)
    order=list(reversed(copies)) if reverse else copies
    for index,(copied,seed) in enumerate(zip(order,seeds)):
        run.call([command(2,copied,seed,0)],label+":backward-hidden-leaf"+str(index))
        checked(run,row,actual,["backward",index,"after"],leaf,[],copied,seed,owned,public,label+":hidden-state"+str(index))
        run.call([command(3,leaf)],label+":hidden-leaf-not-public"+str(index),status=1)
        run.call([command(7,copied)],label+":drop-copy"+str(index));owned.remove(copied);public.remove(copied)
        if index==0:
            run.memory(label+":one-copy-remains").population(owned,public,include_gradients=True)
    run.memory(label+":root-and-gradient-reclaimed").population(seeds,seeds)
    run.call([command(7,seed) for seed in seeds],label+":release-seeds")
    run.memory(label+":reclaimed").population([],[])
    return dict(id=label,status="PASS",backward_after_hidden_root=2,drop_order_reversed=reverse,all_owners_reclaimed=True)

def lifetime_view(run,row,actual,mixed=False):
    label="lifetime:"+("mixed-leaf-view-copy" if mixed else "hidden-source-view")
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],label+":leaf")[0]["value"]
    seed=run.call([s.create(row["seeds"][0])],label+":seed")[0]["value"]
    views=[]
    for index,g in enumerate(row["views"]):
        views.append(run.call([view_command(views[-1] if views else leaf,g)],label+":view"+str(index))[0]["value"])
    extra=run.call([command(1,leaf)],label+":direct-leaf-copy")[0]["value"] if mixed else None
    copied=run.call([command(1,views[-1],row["format"])],label+":view-copy")[0]["value"]
    owned=[leaf,seed,*views,copied]+([] if extra is None else [extra]);public=list(owned)
    memory=run.memory(label+":initial");memory.population(owned,public)
    if mixed:
        root=memory.tensor(leaf)
        s.need(root["graph_references"]<=root["view_children"] and root["graph_references"]==2,
               "mixed graph also exercises inherited view-bound fast path")
    run.call([command(7,v) for v in reversed(views)]+[command(7,leaf)],label+":hide-all-parents")
    public=[h for h in public if h not in [leaf,*views]]
    run.memory(label+":private-parent-census").population(owned,public)
    run.call([command(2,copied,seed,0)],label+":backward")
    checked(run,row,actual,["backward",0,"after"],leaf,views,copied,seed,owned,public,label+":actual-private-gradient")
    run.call([command(7,copied)],label+":drop-view-copy")
    if extra is not None:
        run.memory(label+":direct-copy-still-retains-root").population([leaf,seed,extra],[seed,extra],include_gradients=True)
        run.call([command(7,extra)],label+":drop-final-direct-copy")
    run.memory(label+":only-seed").population([seed],[seed])
    run.call([command(7,seed)],label+":drop-seed");run.memory(label+":reclaimed").population([],[])
    return dict(id=label,status="PASS",private_view_chain_depth=len(views),mixed_independent_copy=mixed,all_owners_reclaimed=True)

def mutation(run,row,actual):
    label="mutation:"+row["id"];tagged=dict(row,id=label)
    leaf=run.call([s.create(row["leaf"])],label+":leaf")[0]["value"]
    alias=run.call([pressure.alias(leaf,row["leaf"])],label+":plain-source-alias")[0]["value"]
    run.call([(202,1,1,leaf)],label+":requires-grad")
    seed=run.call([s.create(row["seeds"][0])],label+":seed")[0]["value"]
    views=[]
    for index,g in enumerate(row["views"]):
        views.append(run.call([view_command(views[-1] if views else leaf,g)],label+":view"+str(index))[0]["value"])
    copied=run.call([command(1,views[-1] if views else leaf,row["format"])],label+":copy")[0]["value"]
    before=run.memory(label+":copy-before-mutation").snapshot(copied,leaf)
    run.call([(204,1,2,alias,2,9,0,0),(147,1,5,alias)],label+":mutate-source-and-release-plain-alias")
    owned=[leaf,seed,*views,copied]
    changed=checked(run,tagged,actual,["mutated"],leaf,views,copied,seed,owned,owned,label+":mutated-state")
    s.need(changed["copy"]==before,"independent native copy retains all bytes, Version and identity after source mutation")
    run.call([command(2,copied,seed,0)],label+":backward-after-source-mutation")
    checked(run,tagged,actual,["after"],leaf,views,copied,seed,owned,owned,label+":actual-gradient")
    run.call([command(4,leaf),command(7,copied),*[command(7,v) for v in reversed(views)],command(7,leaf),command(7,seed)],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    return dict(id=label,status="PASS",source_version_increment=1,source_fill_value=9,copy_state_unchanged=True,
                backward_after_source_mutation=True,all_owners_reclaimed=True)

pressure=load(HERE.parent/"rankn_strided_autograd_resources_v4/cases.py","clone_original_resource_pressure")
# The original pressure functions import the same transport source through a
# distinct module instance. Give them this instance so Payload class identity
# agrees with Runner.packet; no pressure, allocation or expected-status code changes.
s.need(Path(pressure.s.__file__).resolve()==Path(s.__file__).resolve(),"byte-identical original pressure transport")
pressure.s=s
limits=load(HERE.parent/"rankn_strided_autograd_resources_v4/limits.py","clone_actual_child_limits")
ResourceRunner=limits.make_runner(SimpleNamespace(Runner=Runner,s=s))

def resources(run,row,actual,backward):
    label="resources:"+("backward" if backward else "forward")
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],label+":leaf")[0]["value"]
    seed=run.call([s.create(row["seeds"][0])],label+":seed")[0]["value"]
    copied=run.call([command(1,leaf,row["format"])],label+":copy")[0]["value"] if backward else None
    owned=[leaf,seed]+([] if copied is None else [copied])
    run.memory(label+":before-pressure").population(owned,owned)
    crowded=pressure.pressure(run,1 if backward else 0,label+":pressure")
    bound=run.limit_address_space(label)
    run.call([command(5,leaf)],label+":bounded-query-preflight")
    _,before=pressure.table_state(run,label+":bounded-before")
    operation=command(2,copied,seed,0) if backward else command(1,leaf,row["format"])
    request_sha=s.sha(s.wire.packet([operation]))
    run.call([operation],label+":actual-oom",status=3)
    _,after=pressure.table_state(run,label+":bounded-after")
    s.need(before==after,"complete committed tables identical after real allocation failure")
    restored=run.restore_address_space(label)
    pressure.release_pressure(run,crowded,label)
    run.memory(label+":pressure-released").population(owned,owned)
    reply=run.call([operation],label+":identical-request-recovery")[0]
    s.need(s.sha(s.wire.packet([operation]))==request_sha,"identical complete request recovers in same native process")
    if not backward:
        copied=reply["value"];owned.append(copied)
        checked(run,row,actual,["after_construct"],leaf,[],copied,None,owned,owned,label+":recovered-copy")
        run.call([command(2,copied,seed,0)],label+":recovered-backward")
    else: s.need(reply["value"]==1,"same native backward recovers")
    checked(run,row,actual,["backward",0,"after"],leaf,[],copied,seed,owned,owned,label+":actual-recovered-gradient")
    run.call([command(4,leaf),command(7,copied),command(7,leaf),command(7,seed)],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    return dict(id=label,status="PASS_ACTUAL_OOM_AND_IDENTICAL_REQUEST_RECOVERY",actual_status=3,
        domain="Storage row growth under actual child soft RLIMIT_AS",pressure=crowded,
        address_space_limit=bound,restored_address_space_limit=restored,bounded_owner_before=before,
        identical_recovery_request_sha256=request_sha,whole_owner_rollback=True,all_owners_reclaimed=True)

def replay(directory,actual_by_id):
    reader=cas_module.Reader(directory/"owner-cas")
    witnesses=[json.loads(line) for line in (directory/"owner-witnesses.jsonl").read_text().splitlines()]
    by_label={row["label"]:row for row in witnesses}
    s.need(len(by_label)==len(witnesses),"unique complete Owner witness labels")
    for witness in witnesses:
        raw=reader.get(witness["sha256"],witness["length"])
        s.need(s.sha(raw)==witness["sha256"],"complete captured Owner decoded losslessly")
    states=0
    for line in (directory/"states.jsonl").read_text().splitlines():
        event=json.loads(line);witness=by_label[event["label"]]
        s.need(witness["sha256"]==event["owner_sha256"] and witness["length"]==event["owner_bytes"],"actual Owner event bound")
        memory=observer.Memory(reader.get(event["owner_sha256"],event["owner_bytes"]))
        value=memory.state(event["leaf"],event["views"],event["copied"],event["seed"],event["owned"],event["public"])
        expected=actual_state(actual_by_id[event["id"]],event["actual_path"])
        s.need(cases.digest(value)==event["state_sha256"] and not observer.compare_state(value,expected,event["label"]),
               "independent full Owner replay and unchanged actual Torch predicate")
        states+=1
    return dict(owner_observations=len(witnesses),actual_states=states,all_raw_owners_read=True,all_actual_states_revalidated=True)

def producer_inventory():
    paths=set(HERE.glob("*.py"))|{HERE/"inputs-lock.json"}
    production=ROOT/"tools/current_runtime/rankn_clone_autograd_v1"
    paths.update(production.glob("*.py"));paths.update(production.glob("*.hepta"));paths.add(production/"emission.json")
    paths.update(ROOT/name for name in reference.inventory())
    paths.update(ROOT/name for name in (
        "tests/rankn_expand_v1/run.py","tests/rankn_expand_v1/fixed_cases.py",
        "tests/rankn_views/observer.py","tests/rankn_views/owner_cas.py",
        "tests/differentiable_view_native_review/protocol.py","tests/differentiable_view_native_review/owner_client.py",
        "tests/rankn_strided_autograd_v1/observer.py","tests/rankn_strided_chained_autograd_fix_v1/observer.py",
        "tests/rankn_strided_autograd_resources_v4/cases.py","tests/rankn_strided_autograd_resources_v4/limits.py",
        "tests/rankn_strided_autograd_v1/native.py","tests/f64_trunc_profile_v1/cold_build.py"))
    return {str(path.relative_to(ROOT)):s.sha(path.read_bytes()) for path in sorted(paths)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("binary","build-report","parent-source","reference","mutation-reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--expected-source-sha256",required=True)
    parser.add_argument("--expected-parent-sha256",default="b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e")
    args=parser.parse_args();s.need(__debug__,"assertions enabled")
    rows,observed,ref_report=read_reference(args.reference)
    mutation_rows,mutation_observed,mutation_report=mutation_reference.read(args.mutation_reference)
    by_id={row["id"]:(row,actual) for row,actual in zip(rows,observed)}
    actual_by_id={actual["id"]:actual for actual in observed}
    actual_by_id.update({"mutation:"+actual["id"]:actual for actual in mutation_observed})
    bound=binder.bind(args.build_report,args.binary,args.expected_source_sha256,args.parent_source,args.expected_parent_sha256)
    sources=producer_inventory();args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"inputs.json").write_text(json.dumps(dict(build=bound,reference_report=ref_report,
        reference_path=str(args.reference.resolve()),sources=sources,owner_observer_derivation=observer.DERIVATION),sort_keys=True,indent=2)+"\n")
    active=None;sessions=[];numerical=[];lifetimes=[];resource_results=[];mutations=[];control_result=None;started=time.monotonic()
    def start(name,resource=False):
        nonlocal active
        path=args.output/name;path.mkdir()
        active=(ResourceRunner if resource else Runner)(args.binary,path,owner_cas=True)
    def finish():
        nonlocal active
        run=active;run.finish();active=None
        session=dict(directory=run.output.name,frames=run.calls,owners=run.owners,rollback_frames=run.rollbacks,
            exit_code=run.session.exit_code,stdout_EOF=True,stderr_EOF=True,owner_storage=run.cas.report())
        s.need(session["exit_code"]==0,"complete native process exited cleanly")
        session["independent_replay"]=replay(run.output,actual_by_id)
        sessions.append(session)
    try:
        start("controls");control_result=controls(active,rows[0]);finish()
        for reverse in (False,True):
            start("lifetime-two-copies-"+str(int(reverse)))
            lifetimes.append(lifetime_two_copies(active,rows[0],observed[0],reverse));finish()
        for mixed in (False,True):
            row,actual=by_id["view-r05-d"+("8" if mixed else "1")+"-transpose-m0"]
            start("lifetime-view-"+str(int(mixed)))
            lifetimes.append(lifetime_view(active,row,actual,mixed));finish()
        for backward in (False,True):
            start("resources-"+("backward" if backward else "forward"),resource=True)
            resource_results.append(resources(active,rows[0],observed[0],backward));finish()
        for index,(row,actual) in enumerate(zip(mutation_rows,mutation_observed)):
            start("mutation-"+str(index).zfill(2));mutations.append(mutation(active,row,actual));finish()
        for offset in range(0,len(rows),BATCH):
            start("population-"+str(offset//BATCH).zfill(3))
            for row,actual in zip(rows[offset:offset+BATCH],observed[offset:offset+BATCH]):
                numerical.append(execute(active,row,actual))
            finish()
            print(json.dumps(dict(stage="native-clone-autograd",completed=len(numerical))),flush=True)
        after=binder.bind(args.build_report,args.binary,args.expected_source_sha256,args.parent_source,args.expected_parent_sha256)
        s.need(after==bound and producer_inventory()==sources and read_reference(args.reference)[2]==ref_report,
               "every source, full native build and actual reference unchanged through complete execution/replay")
        s.need(mutation_reference.read(args.mutation_reference)[2]==mutation_report,"whole actual mutation reference unchanged")
        report=dict(schema="heptatorch.rankn-clone-autograd.native.v1",status="PASS_NATIVE_ACTUAL_TORCH_CLONE_AUTOGRAD",
            build=bound,post_execution_build=after,reference=ref_report,source_files=sources,
            cases=len(numerical),clone_calls=len(numerical),backward_calls=4*len(numerical),gradient_clears=len(numerical),
            view_calls=sum(row["view_calls"] for row in numerical),protocol_controls=control_result,
            lifetimes=lifetimes,resources=resource_results,mutations=mutations,mutation_reference=mutation_report,
            actual_oom_refusals=len(resource_results),
            identical_request_recoveries=len(resource_results),sessions=sessions,numerical_cases=numerical,
            frames=sum(row["frames"] for row in sessions),owner_observations=sum(row["owners"] for row in sessions),
            raw_states_replayed=sum(row["independent_replay"]["actual_states"] for row in sessions),
            native_executed=True,fresh_torch_executed=False,actual_torch_reference=True,whole_owner_tables=True,
            copy_to_copy=False,higher_order=False,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
        (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
        print(json.dumps({key:report[key] for key in ("status","cases","backward_calls","frames","owner_observations","actual_oom_refusals","raw_states_replayed")}))
    except BaseException:
        failure=traceback.format_exc();cleanup=None
        if active is not None:
            try: active.owner("failure-owner");active.finish()
            except BaseException as error: cleanup=repr(error)
        (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL_NATIVE_CLONE_AUTOGRAD",traceback=failure,
            cleanup_error=cleanup,completed=numerical,lifetimes=lifetimes,resources=resource_results,mutations=mutations,sessions=sessions,
            build=bound,source_files=sources),sort_keys=True,indent=2)+"\n")
        raise

if __name__=="__main__":main()
