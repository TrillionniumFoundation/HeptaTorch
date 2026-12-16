#!/usr/bin/env python3
"""Capture all fixed retained1908 outcomes on frozen2436 without a host gradient model."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=HERE.parent/"rankn_strided_chained_layout_v1/native.py"
ORIGINAL_SHA="585d60fc501ec790968936f0d4de74887a3d1491474abc16d4d032b15c7bba51"
POPULATION="26d340c3e9f638449eb959a088cafb7f0fa5a856d2d915c5ad5e88f5218e6542"
OPCODE=60017
BAD_HEADER=(OPCODE,2,0,0,0,0,0,0)
def load(path,name,sha=None):
    raw=path.read_bytes()
    if sha is not None and hashlib.sha256(raw).hexdigest()!=sha:
        raise ValueError("complete frozen producer: "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
    if path.read_bytes()!=raw:raise ValueError("whole producer changed through import")
    return value
base=load(ORIGINAL,"retained1908_entire_qualified2436_native",ORIGINAL_SHA)
s,need,identity,bind=base.s,base.need,base.identity,base.bind
cases=load(HERE/"cases.py","retained1908_fixed_population")
reader=load(HERE/"reference_rows.py","retained1908_whole_actual_reader")
observer=load(HERE/"baseline_observer.py","retained1908_complete_old2436_owner",
    "5e480f622aa9cd7fa20b3063a83f73112561e6b2dc827a7e4520c9469ef0bd98")
class Runner(base.Runner):
    def memory(self,label):
        return observer.Memory(self.owner(label)["bytes"])
def command(action,first=0,second=0,third=0):
    return (OPCODE,1,action,first,second,third,0,0)
def view_command(parent,geometry):
    words=[geometry["dtype"],len(geometry["shape"]),geometry["offset"],geometry["storage_elements"],
           *geometry["shape"],*geometry["strides"]]
    raw=struct.pack("<"+"Q"*len(words),*words)
    return command(1,parent,s.wire.Payload(raw),len(raw))
def alias_command(leaf,geometry):
    words=[geometry["dtype"],len(geometry["shape"]),geometry["offset"],geometry["storage_elements"],
           *geometry["shape"],*geometry["strides"]]
    raw=struct.pack("<"+"Q"*len(words),*words)
    return (147,1,6,leaf,s.wire.Payload(raw),len(raw),0,0)
def retention_command(handle):
    return (93,handle,0,0,0,0,0,0)
def gradient_command(handle,leaf=False):
    return command(3,handle) if leaf else (91,handle,0,0,0,0,0,0)
def clear_command(handle,leaf=False):
    return command(4,handle) if leaf else (92,handle,0,0,0,0,0,0)
def state(run,row,expected,leaf,views,seed,owned,public,label,differences):
    memory=run.memory(label+":owner")
    value=memory.state(leaf,views,seed,owned,public)
    differences.extend(observer.compare_state(value,expected,label))
    alias=getattr(run,"alias",None)
    value["alias"]=None if alias is None else memory.snapshot(alias,leaf)
    if (value["alias"] is None)!=(expected["alias"] is None):
        differences.append(dict(path=label+".alias.present",native=value["alias"] is not None,torch=expected["alias"] is not None))
    elif alias is not None:
        for key in (*observer.VALUES,"torch_dtype","shares_storage"):
            if value["alias"][key]!=expected["alias"][key]:
                differences.append(dict(path=label+".alias."+key,native=value["alias"][key],torch=expected["alias"][key]))
        for key in observer.FLAGS:
            if value["alias"]["identity"][key]!=expected["alias"]["identity"][key]:
                differences.append(dict(path=label+".alias.identity."+key,
                    native=value["alias"]["identity"][key],torch=expected["alias"]["identity"][key]))
    return value
def compare_status(status,expected,label,differences):
    actual="success" if status==0 else "error"
    if actual!=expected:
        differences.append(dict(path=label+".status",native_status=status,native=actual,torch=expected))
def prefix(run,requests,label):
    status,replies=run.attempt([*requests,BAD_HEADER],label+":whole-frame-rollback")
    need(status!=0 and replies==[],"invalid suffix commits neither a Tensor nor a partial gradient")
    return status
def retain_event(run,row,event,target,leaf,views,owned,label,differences):
    before=state(run,row,event["before"],leaf,views,None,owned,owned,label+":before",differences)
    request=retention_command(target)
    rollback_status=prefix(run,[request],label)
    status,replies=run.attempt([request],label+":execute")
    compare_status(status,event["status"],label,differences)
    if not status:need(replies[0]["value"]==1 and replies[0]["payload"]==b"","actual native retention acknowledgement")
    after=state(run,row,event["after"],leaf,views,None,owned,owned,label+":after",differences)
    query_status,query=run.attempt([(94,target,0,0,0,0,0,0)],label+":retains-query")
    if not query_status:
        memory=run.memory(label+":query-owner")
        need(query[0]["value"]==int(memory.tensor(target)["retains_grad"]) and query[0]["payload"]==b"",
             "public retains query equals exact native row metadata")
    return dict(repetition=event["repetition"],before=before,after=after,native_status=status,
        prefix_status=rollback_status,query_status=query_status,
        query_value=None if query_status else query[0]["value"])
def getter(run,target,observed,owned,label,leaf=False):
    status,replies=run.attempt([gradient_command(target,leaf)],label+":getter")
    value=dict(native_status=status,value=None)
    if status:return value
    token=replies[0]["value"]
    need(replies[0]["payload"]==b"","actual gradient getter response has no hidden payload")
    value["value"]=token
    if token:
        need(observed is not None,"published gradient corresponds to an actual bound descriptor")
        readings=run.call([command(5,token),command(6,token)],label+":query-values")
        base.base.old.check_wire(observed,token,*readings)
        run.memory(label+":public-gradient-owner").population([*owned,token],[*owned,token],include_gradients=True)
        run.call([command(7,token)],label+":release-gradient")
        run.call([command(5,token)],label+":stale-gradient",status=1)
        value["stale_refusals"]=1
    else:
        need(observed is None,"nullable getter agrees with every actual gradient binding word")
        value["stale_refusals"]=0
    return value
def execute(run,row,actual):
    label=row["id"];outcome=actual["outcome"]
    need(actual["recipe"]==row and actual["actual_torch_executed"] is True and outcome["status"]=="success"
         and len(outcome["constructions"])==row["chain_depth"] and len(outcome["backward"])==4,
         "full pre-frozen actual retained population, never a host mathematical model")
    leaf=run.call([s.create(row["leaf"])],label+":plain-leaf")[0]["value"]
    run.alias=None
    if row["mutation"] is not None:
        run.alias=run.call([alias_command(leaf,row["leaf"])],label+":detached-alias")[0]["value"]
    run.call([(202,1,1,leaf)],label+":requires-grad")
    seeds=[r["value"] for r in run.call([s.create(v) for v in row["seeds"]],label+":seeds")]
    owned=[leaf,*([] if run.alias is None else [run.alias]),*seeds]
    views=[];differences=[]
    initial=state(run,row,actual["initial"],leaf,views,None,owned,owned,label+":initial",differences)
    memory=run.memory(label+":seeds-before");memory.population(owned,owned)
    seeds_before=[memory.snapshot(seed,leaf) for seed in seeds]
    for value,expected in zip(seeds_before,actual["seeds_before"]):
        need(all(value[k]==expected[k] for k in observer.VALUES),"all complete literal seed bytes and geometry")
    leaf_retention=[]
    for event in outcome["leaf_retention"]:
        leaf_retention.append(retain_event(run,row,event,leaf,leaf,views,owned,
            label+":leaf-retain-"+str(event["repetition"]),differences))
    constructions=[]
    for index,(geometry,event) in enumerate(zip(row["views"],outcome["constructions"])):
        before=state(run,row,event["before"],leaf,views,None,owned,owned,label+":construct-"+str(index)+":before",differences)
        request=view_command(leaf if not views else views[-1],geometry)
        rollback_status=prefix(run,[request],label+":construct-"+str(index))
        replies=run.call([request,command(5,s.wire.reference(1)),command(6,s.wire.reference(1))],
            label+":construct-"+str(index))
        view=replies[0]["value"];need(view not in owned and event["status"]=="success","actual original geometric construction")
        views.append(view);owned.append(view)
        after=state(run,row,event["after"],leaf,views,None,owned,owned,label+":construct-"+str(index)+":after",differences)
        base.base.old.check_wire(after["views"][-1],view,replies[1],replies[2])
        constructions.append(dict(index=index,before=before,after=after,native_status=0,prefix_status=rollback_status))
    constructed=state(run,row,outcome["after_construct"],leaf,views,None,owned,owned,label+":constructed",differences)
    retention=[]
    for ordinal,event in enumerate(outcome["retention"]):
        target=event["target"]
        value=retain_event(run,row,event,views[target],leaf,views,owned,
            label+":view-retain-"+str(ordinal),differences)
        value["target"]=target;retention.append(value)
    mutation=None
    if outcome["mutation"] is not None:
        event=outcome["mutation"]
        before=state(run,row,event["before"],leaf,views,None,owned,owned,label+":mutation:before",differences)
        request=(204,1,2,run.alias,2,9,0,0)
        rollback_status=prefix(run,[request],label+":mutation")
        status,replies=run.attempt([request],label+":mutation:execute")
        compare_status(status,event["status"],label+":mutation",differences)
        after=state(run,row,event["after"],leaf,views,None,owned,owned,label+":mutation:after",differences)
        mutation=dict(native_status=status,before=before,after=after,prefix_status=rollback_status)
    backward=[];stale=0
    for index,(seed,event) in enumerate(zip(seeds,outcome["backward"])):
        step=label+":backward-"+str(index)
        before=state(run,row,event["before"],leaf,views,seed,owned,owned,step+":before",differences)
        request=command(2,views[-1],seed,int(row["retain_graph"][index]))
        rollback_status=prefix(run,[request],step)
        status,replies=run.attempt([request],step+":execute")
        compare_status(status,event["status"],step,differences)
        if not status:need(replies[0]["value"]==1 and replies[0]["payload"]==b"","actual native graph backward acknowledgement")
        after=state(run,row,event["after"],leaf,views,seed,owned,owned,step+":after",differences)
        reads=[getter(run,leaf,after["leaf_gradient"],owned,step+":leaf-gradient",leaf=True)]
        reads.extend(getter(run,view,after["view_gradients"][i],owned,step+":view-gradient-"+str(i))
            for i,view in enumerate(views))
        stale+=sum(v.get("stale_refusals",0) for v in reads)
        value=dict(index=index,before=before,after=after,native_status=status,prefix_status=rollback_status,
            gradient_getters=reads,retain_graph=row["retain_graph"][index],create_graph=False)
        if index==row["clear_gradient_after_backward"]:
            requests=[clear_command(leaf,leaf=True),*[clear_command(views[t]) for t in row["retained_view_indices"]]]
            rollback=prefix(run,requests,step+":clear")
            cleared=[];clear_status=0;assignments=[]
            for ordinal,request in enumerate(requests):
                status_i,replies_i=run.attempt([request],step+":clear:execute-"+str(ordinal))
                assignments.append(dict(index=ordinal,native_status=status_i,values=[v["value"] for v in replies_i]))
                cleared.extend(replies_i)
                if status_i and not clear_status:clear_status=status_i
            compare_status(clear_status,event["clear_gradient"]["status"],step+":clear",differences)
            if not clear_status:need(all(v["value"]==1 and v["payload"]==b"" for v in cleared),"all actual None gradient assignments")
            clear_after=state(run,row,event["clear_gradient"]["after"],leaf,views,seed,owned,owned,
                step+":clear:after",differences)
            value["clear_gradient"]=dict(native_status=clear_status,prefix_status=rollback,assignments=assignments,after=clear_after)
        backward.append(value)
    final=state(run,row,actual["final"],leaf,views,None,owned,owned,label+":final",differences)
    memory=run.memory(label+":seeds-after");memory.population(owned,owned,include_gradients=True)
    seeds_after=[memory.snapshot(seed,leaf) for seed in seeds]
    need(seeds_after==seeds_before,"entire original seed Tensor, geometry, Storage and Version unchanged")
    run.call([command(4,leaf),*[command(7,view) for view in reversed(views)],command(7,leaf),
        *([] if run.alias is None else [(147,1,5,run.alias)]),*[(147,1,5,seed) for seed in seeds]],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    for index,view in enumerate(views):
        run.call([command(5,view)],label+":stale-view-"+str(index),status=1);stale+=1
    if run.alias is not None:
        run.call([(147,1,2,run.alias)],label+":stale-alias",status=1);stale+=1
    returns=[*leaf_retention,*retention]
    return dict(id=label,recipe_sha256=cases.digest(row),actual_reference_sha256=cases.digest(actual),
        status="OBSERVED_OLD2436_RETAINED_GRADIENT_DIFFERENCES" if differences else "OBSERVED_OLD2436_RETAINED_GRADIENT_AGREEMENT",
        initial=initial,leaf_retention=leaf_retention,constructions=constructions,after_construct=constructed,
        retention=retention,mutation=mutation,backward=backward,final=final,seeds_before=seeds_before,seeds_after=seeds_after,
        actual_differences=differences,view_constructions=len(views),retention_calls=len(returns),
        retention_success=sum(v["native_status"]==0 for v in returns),
        retention_refusals=sum(v["native_status"]!=0 for v in returns),
        backward_calls=len(backward),backward_success=sum(v["native_status"]==0 for v in backward),
        backward_refusals=sum(v["native_status"]!=0 for v in backward),
        mutation_calls=int(mutation is not None),gradient_clear_calls=1,
        complete_frame_rollback_attempts=len(returns)+len(views)+len(backward)+1+int(mutation is not None),
        stale_refusals=stale,all_owners_reclaimed=True,native_opcode=OPCODE,
        native_executed=True,actual_torch_executed_this_run=False)
COUNT_FIELDS=("view_constructions","retention_calls","retention_success","retention_refusals",
    "backward_calls","backward_success","backward_refusals","mutation_calls","gradient_clear_calls",
    "complete_frame_rollback_attempts","stale_refusals")
def empty_counts():
    return dict(cases_attempted=0,cases_completed=0,full_agreements=0,actual_mismatches=0,capture_failures=0,
        **{key:0 for key in COUNT_FIELDS})
def count_result(counts,result):
    counts["cases_completed"]+=1
    counts["full_agreements"]+=int(not result["actual_differences"])
    counts["actual_mismatches"]+=len(result["actual_differences"])
    for name in COUNT_FIELDS:counts[name]+=result[name]
def producer_paths():
    paths=set(base.producer_paths())
    paths.update(ROOT/name for name in reader.SOURCE_NAMES)
    paths.update((Path(__file__).resolve(),HERE/"baseline_observer.py",ORIGINAL))
    return sorted(paths)
def arguments(parser):
    for name in ("runtime","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);arguments(parser);args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete native baseline")
    binary,build_path,reference_dir=(p.resolve(strict=True) for p in (args.runtime,args.build_report,args.reference))
    build=bind(binary,build_path)
    recipes=cases.cases();need(len(recipes)==1908 and cases.digest(recipes)==POPULATION,"entire pre-frozen retained1908 population")
    actual,reference=reader.read(reference_dir,recipes)
    args.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        name=path.relative_to(ROOT).as_posix();raw=path.read_bytes()
        sources[name]=dict(bytes=len(raw),sha256=s.sha(raw))
        copied=args.output/"producer"/name;copied.parent.mkdir(parents=True,exist_ok=True);copied.write_bytes(raw)
        need(identity(copied)==sources[name],"every entire native baseline producer preserved")
    sessions=[];failures=[];counts=empty_counts()
    with gzip.open(args.output/"cases.jsonl.gz","xb",compresslevel=3) as output:
        for index,(row,observed) in enumerate(zip(recipes,actual)):
            directory=args.output/("case-%04d"%index);directory.mkdir()
            run=Runner(binary,directory,owner_cas=True);counts["cases_attempted"]+=1
            try:
                result=execute(run,row,observed);count_result(counts,result)
            except BaseException as error:
                capture_error=None
                try:run.owner("unexpected-baseline-failure-full-owner")
                except BaseException as capture:capture_error=repr(capture)
                result=dict(id=row["id"],status="FAIL_OLD2436_RETAINED_BASELINE_CAPTURE",error=repr(error),
                    traceback=traceback.format_exc(),recipe_sha256=cases.digest(row),
                    actual_reference_sha256=cases.digest(observed),owner_capture_error=capture_error)
                counts["capture_failures"]+=1;failures.append(dict(id=row["id"],error=repr(error),directory=directory.name))
            run.finish()
            session=dict(directory=directory.name,frames=run.calls,owner_observations=run.owners,
                rollback_frames=run.rollbacks,exit_code=run.session.exit_code,stdout_EOF=True,stderr_EOF=True,
                owner_storage=run.cas.report())
            sessions.append(session);result.update(directory=directory.name,session=session)
            output.write(cases.canonical(result)+b"\n");output.flush()
            if (index+1)%64==0 or index+1==len(recipes):
                print(json.dumps(dict(attempted=index+1,counts=counts)),flush=True)
    post=bind(binary,build_path)
    need(post==build and reader.read(reference_dir,recipes)[1]==reference,"entire old image and actual reference unchanged")
    need(all(identity(ROOT/name)==pin for name,pin in sources.items()),"all whole baseline producers unchanged")
    result=dict(schema="heptatorch.retained1908.old2436-baseline.v1",
        status="OPEN_OLD2436_RETAINED_GRADIENT_DIFFERENTIAL" if not failures else "FAIL_COMPLETE_RETAINED_BASELINE_CAPTURE",
        population_sha256=POPULATION,population_coverage=cases.coverage(recipes),counts=counts,
        build=build,post_execution_build=post,reference=reference,sources=sources,sessions=sessions,failures=failures,
        complete_cases=identity(args.output/"cases.jsonl.gz"),complete_population_attempted=True,
        frames=sum(v["frames"] for v in sessions),owner_observations=sum(v["owner_observations"] for v in sessions),
        rollback_frames=sum(v["rollback_frames"] for v in sessions),observer_derivation=observer.DERIVATION,
        native_executed=True,actual_torch_differential=True,actual_torch_executed_this_run=False,
        host_tensor_arithmetic=False,old2436_sources_modified=False,refusals_relabelled_as_success=False,
        retained_nonleaf_gradients_qualified=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","frames","owner_observations","rollback_frames")}),flush=True)
    need(not failures,"complete original retained1908 baseline captured without hidden harness failures")
if __name__=="__main__":main()
