#!/usr/bin/env python3
"""Record all fixed1692 outcomes on frozen2414; never model a Tensor or gradient."""
import argparse
import ast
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
ORIGINAL=HERE.parent/"rankn_strided_chained_autograd_fix_v1/native.py"
ORIGINAL_SHA="2cef6384ac467d3e7cc36fd3af0cc0b002c659c77a1edc08f7660b3e7de735c0"
SEMANTIC=HERE.parent/"rankn_strided_chained_autograd_v1/native.py"
SEMANTIC_SHA="c582ce247a8a8826f175bae31751e13665ef85f6d1418bc27c5a01f3b4a38343"
POPULATION="967ed0f5c71cee4e9610d30fac977fcf0cda8357316652a867db28baec6f73e9"
OPCODE=60016
BAD_HEADER=(OPCODE,2,0,0,0,0,0,0)

def load(path,name,sha=None):
    raw=path.read_bytes()
    if sha is not None and hashlib.sha256(raw).hexdigest()!=sha:
        raise ValueError("whole frozen producer: "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if path.read_bytes()!=raw:raise ValueError("entire producer changed through import")
    return module

base=load(ORIGINAL,"layout1692_exact2414_native",ORIGINAL_SHA)
s,need,observer=base.s,base.s.need,base.observer
cases=load(HERE/"cases.py","layout1692_frozen_population")
reader=load(HERE/"reference_rows.py","layout1692_entire_actual_reader")
identity=base.identity
bind=base.bind

class Runner(base.Runner):
    def attempt(self,commands,label):
        before=self.owner(label+":before")
        request=s.wire.packet(commands)
        response=self.session.exchange(request)
        actual,replies=s.wire.parse(response)
        self.calls+=1
        record=dict(label=label,frame=self.calls,expected_status=None,actual_status=actual,
            request_sha256=s.sha(request),response_sha256=s.sha(response))
        if actual:
            after=self.owner(label+":after")
            record["owner_unchanged"]=before==after
            self.rollbacks+=1
            need(before==after,(label,"complete committed Owner and pointer on actual refusal"))
            need(replies==[],(label,"refusal publishes no partial result"))
        else:
            need(len(replies)==len(commands) and [r["opcode"] for r in replies]==[c[0] for c in commands],
                 (label,"every ordered success response"))
        self.frames.write(json.dumps(record,sort_keys=True)+"\n")
        self.frames.flush()
        return actual,replies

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

def derive_original_steps():
    raw=SEMANTIC.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==SEMANTIC_SHA,"complete unchanged original numerical and ownership gate")
    text=raw.decode()
    functions={n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
    selected="\n\n".join(functions[name] for name in ("continuity","execute_step"))+"\n"
    scope=dict(globals(),old=base.old)
    exec(compile(selected,str(HERE/"unchanged-original-backward-functions.py"),"exec"),scope)
    need(SEMANTIC.read_bytes()==raw,"whole original step producer unchanged")
    return scope["continuity"],scope["execute_step"],dict(original=identity(SEMANTIC),
        unchanged_functions=["continuity","execute_step"],selected_sha256=s.sha(selected.encode()),
        complete_original_functions_unchanged=True,host_tensor_arithmetic=False)

continuity,execute_step,STEP_DERIVATION=derive_original_steps()

def execute(run,row,actual):
    label=row["id"]
    need(actual["recipe"]==row and actual["actual_torch_executed"] is True
         and actual["outcome"]["status"]=="success"
         and len(actual["outcome"]["constructions"])==row["chain_depth"]
         and len(actual["outcome"]["backward"])==4
         and all(item["status"]=="success" for item in actual["outcome"]["backward"]),
         "complete fixed actual1692 outcome without a host mathematical model")
    leaf=run.call([s.create(row["leaf"])],label+":plain-leaf")[0]["value"]
    run.alias=None
    if row["mutation"] is not None:
        run.alias=run.call([alias_command(leaf,row["leaf"])],label+":detached-alias")[0]["value"]
    run.call([(202,1,1,leaf)],label+":requires-grad")
    seeds=[reply["value"] for reply in run.call([s.create(seed) for seed in row["seeds"]],label+":seeds")]
    owned=[leaf,*([] if run.alias is None else [run.alias]),*seeds]
    views,differences=[],[]
    initial=state(run,row,actual["initial"],leaf,views,None,owned,owned,label+":initial",differences)
    memory=run.memory(label+":seeds-before")
    memory.population(owned,owned)
    seeds_before=[memory.snapshot(seed,leaf) for seed in seeds]
    for value,expected in zip(seeds_before,actual["seeds_before"]):
        need(all(value[key]==expected[key] for key in observer.VALUES),"all unchanged literal seed bits")
    constructions=[]
    prefix_attempts=0
    refusal=None
    for index,(geometry,expected) in enumerate(zip(row["views"],actual["outcome"]["constructions"])):
        before=state(run,row,expected["before"],leaf,views,None,owned,owned,
            label+":construct-"+str(index)+":before",differences)
        create=view_command(leaf if not views else views[-1],geometry)
        run.call([create,BAD_HEADER],label+":construct-"+str(index)+":whole-frame-rollback",status=7)
        prefix_attempts+=1
        status,replies=run.attempt([create,command(5,s.wire.reference(1)),command(6,s.wire.reference(1))],
            label+":construct-"+str(index))
        if status:
            after=state(run,row,expected["before"],leaf,views,None,owned,owned,
                label+":construct-"+str(index)+":refused",differences)
            need(after==before,"every existing Tensor and gradient identical after refused construction")
            refusal=dict(index=index,native_status=status,actual_status=expected["status"],before=before,after=after)
            constructions.append(dict(index=index,native_status=status,actual_status=expected["status"],before=before,after=after))
            break
        view=replies[0]["value"]
        need(view not in owned and replies[0]["payload"]==b"" and expected["status"]=="success",
             "new actual Tensor handle and original successful Torch construction")
        views.append(view)
        owned.append(view)
        after=state(run,row,expected["after"],leaf,views,None,owned,owned,
            label+":construct-"+str(index)+":after",differences)
        base.old.check_wire(after["views"][-1],view,replies[1],replies[2])
        constructions.append(dict(index=index,native_status=0,actual_status="success",before=before,after=after))
    backward=[]
    mutation=None
    constructed=None
    final=None
    if refusal is None:
        need(len(views)==row["chain_depth"],"every original chain edge actually constructed")
        constructed=state(run,row,actual["outcome"]["after_construct"],leaf,views,None,owned,owned,label+":constructed",differences)
        previous,previous_actual=constructed,actual["outcome"]["after_construct"]
        if row["mutation"] is not None:
            expected=actual["outcome"]["mutation"]
            before=state(run,row,expected["before"],leaf,views,None,owned,owned,label+":before-mutation",differences)
            op=(204,1,2,run.alias,2,9,0,0)
            run.call([op,BAD_HEADER],label+":mutation-prefix-rollback",status=7)
            prefix_attempts+=1
            run.call([op],label+":alias-fill9")
            after=state(run,row,expected["after"],leaf,views,None,owned,owned,label+":after-mutation",differences)
            need(expected["status"]=="success","literal actual shared-Version mutation result")
            mutation=dict(before=before,after=after,native_status=0)
            previous,previous_actual=after,expected["after"]
        for index,(seed,step) in enumerate(zip(seeds,actual["outcome"]["backward"])):
            value,previous,previous_actual=execute_step(run,row,step,index,leaf,views,seed,owned,
                previous,previous_actual,differences)
            backward.append(value)
            prefix_attempts+=1+int(index==row["clear_gradient_after_backward"])
        final=state(run,row,actual["final"],leaf,views,None,owned,owned,label+":final",differences)
    memory=run.memory(label+":seeds-after")
    memory.population(owned,owned,include_gradients=True)
    seeds_after=[memory.snapshot(seed,leaf) for seed in seeds]
    need(seeds_after==seeds_before,"entire seed Tensor/Storage/Version and geometry unchanged")
    run.call([command(4,leaf),*[command(7,view) for view in reversed(views)],command(7,leaf),
        *([] if run.alias is None else [(147,1,5,run.alias)]),*[(147,1,5,seed) for seed in seeds]],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    for index,view in enumerate(views):
        run.call([command(5,view)],label+":stale-view-"+str(index),status=1)
    if run.alias is not None:run.call([(147,1,2,run.alias)],label+":stale-alias",status=1)
    return dict(id=label,recipe_sha256=cases.digest(row),actual_reference_sha256=cases.digest(actual),
        status="OBSERVED_OLD2414_CONSTRUCTION_REFUSAL" if refusal else (
            "OBSERVED_OLD2414_COMPLETE_CHAIN_DIFFERENCES" if differences else "OBSERVED_OLD2414_COMPLETE_CHAIN_AGREEMENT"),
        initial=initial,constructions=constructions,construction_refusal=refusal,
        after_construct=constructed,mutation=mutation,backward=backward,final=final,
        seeds_before=seeds_before,seeds_after=seeds_after,view_constructions=len(views),
        construction_attempts=len(constructions),backward_calls=len(backward),gradient_clear_calls=int(bool(backward)),
        complete_frame_rollback_attempts=prefix_attempts,mutation_calls=int(mutation is not None),
        stale_refusals=len(views)+len(backward)+int(run.alias is not None),
        actual_differences=differences,all_owners_reclaimed=True,native_opcode=OPCODE,
        remaining_constructions_not_attempted=row["chain_depth"]-len(constructions),
        backward_not_attempted=4-len(backward),native_executed=True,actual_torch_executed_this_run=False)

def producer_paths():
    paths=set(base.producer_paths())
    paths.update(ROOT/name for name in reader.SOURCE_NAMES)
    paths.update((Path(__file__).resolve(),ORIGINAL,SEMANTIC,
        HERE/"cases.py",HERE/"reference.py",HERE/"reference_rows.py",HERE/"observe.py",
        HERE/"observed_rows.py",HERE/"reference-derivation.json",
        HERE.parent/"rankn_strided_chained_autograd_fix_v1/native-edits.json"))
    return sorted(paths)

def arguments(parser):
    for name in ("runtime","build-report","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    arguments(parser)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "complete isolated native baseline")
    binary,report,reference_dir=(p.resolve(strict=True) for p in (args.runtime,args.build_report,args.reference))
    build=bind(binary,report)
    recipes=cases.cases()
    need(len(recipes)==1692 and cases.digest(recipes)==POPULATION,"entire pre-frozen1692 population")
    actual,reference=reader.read(reference_dir,recipes)
    args.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        relative=path.relative_to(ROOT).as_posix()
        raw=path.read_bytes()
        sources[relative]=dict(bytes=len(raw),sha256=s.sha(raw))
        copied=args.output/"producer"/relative
        copied.parent.mkdir(parents=True,exist_ok=True)
        copied.write_bytes(raw)
        need(identity(copied)==sources[relative],"whole actual baseline producer saved")
    sessions,failures=[],[]
    counts=dict(cases_attempted=0,cases_completed=0,construction_refusals=0,full_chain_success=0,
        full_chain_agreements=0,view_constructions=0,construction_attempts=0,backward_success=0,
        gradient_clear=0,mutation_executed=0,frame_rollback_attempts=0,stale_refusals=0,
        actual_mismatches=0,capture_failures=0)
    with gzip.open(args.output/"cases.jsonl.gz","xb",compresslevel=3) as output:
        for index,(row,observed) in enumerate(zip(recipes,actual)):
            directory=args.output/("case-%04d"%index)
            directory.mkdir()
            run=Runner(binary,directory,owner_cas=True)
            counts["cases_attempted"]+=1
            try:
                result=execute(run,row,observed)
                counts["cases_completed"]+=1
                refused=result["construction_refusal"] is not None
                counts["construction_refusals"]+=int(refused)
                counts["full_chain_success"]+=int(not refused)
                counts["full_chain_agreements"]+=int(not refused and not result["actual_differences"])
                for target,source in (("view_constructions","view_constructions"),
                    ("construction_attempts","construction_attempts"),("backward_success","backward_calls"),
                    ("gradient_clear","gradient_clear_calls"),("mutation_executed","mutation_calls"),
                    ("frame_rollback_attempts","complete_frame_rollback_attempts"),("stale_refusals","stale_refusals")):
                    counts[target]+=result[source]
                counts["actual_mismatches"]+=len(result["actual_differences"])
            except BaseException as error:
                capture_error=None
                try:run.owner("unexpected-baseline-failure-full-owner")
                except BaseException as capture:capture_error=repr(capture)
                result=dict(id=row["id"],status="FAIL_OLD2414_BASELINE_CAPTURE",error=repr(error),
                    traceback=traceback.format_exc(),recipe_sha256=cases.digest(row),
                    actual_reference_sha256=cases.digest(observed),owner_capture_error=capture_error)
                counts["capture_failures"]+=1
                failures.append(dict(id=row["id"],error=repr(error),directory=directory.name))
            run.finish()
            session=dict(directory=directory.name,frames=run.calls,owner_observations=run.owners,
                rollback_frames=run.rollbacks,exit_code=run.session.exit_code,stdout_EOF=True,
                stderr_EOF=True,owner_storage=run.cas.report())
            sessions.append(session)
            result.update(directory=directory.name,session=session)
            output.write(cases.canonical(result)+b"\n")
            output.flush()
            if (index+1)%64==0 or index+1==len(recipes):
                print(json.dumps(dict(attempted=index+1,counts=counts)),flush=True)
    post=bind(binary,report)
    need(post==build and reader.read(reference_dir,recipes)[1]==reference,"entire old image and actual reference unchanged")
    need(all(identity(ROOT/name)==pin for name,pin in sources.items()),"every complete original producer unchanged")
    result=dict(schema="heptatorch.chained-layout1692.old2414-baseline.v1",
        status="OPEN_OLD2414_CHAINED_LAYOUT_DIFFERENTIAL" if not failures else "FAIL_COMPLETE_BASELINE_CAPTURE",
        population_sha256=POPULATION,population_coverage=cases.coverage(recipes),counts=counts,
        build=build,post_execution_build=post,reference=reference,sources=sources,sessions=sessions,failures=failures,
        complete_cases=identity(args.output/"cases.jsonl.gz"),complete_population_attempted=True,
        frames=sum(item["frames"] for item in sessions),
        owner_observations=sum(item["owner_observations"] for item in sessions),
        rollback_frames=sum(item["rollback_frames"] for item in sessions),
        step_derivation=STEP_DERIVATION,observer_derivation=observer.DERIVATION,
        native_executed=True,actual_torch_differential=True,actual_torch_executed_this_run=False,
        numerical_predicates_unchanged=True,host_tensor_arithmetic=False,
        old2414_sources_modified=False,refusals_relabelled_as_success=False,
        noncontiguous_intermediate_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","frames","owner_observations","rollback_frames")}),flush=True)
    need(not failures,"entire old2414 baseline completely captured")

if __name__=="__main__":
    main()
