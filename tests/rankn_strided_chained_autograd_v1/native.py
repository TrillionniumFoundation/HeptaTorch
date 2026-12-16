#!/usr/bin/env python3
"""Run all frozen1032 chained AsStrided cases in the actual2409 HIA image."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASELINE=HERE/"baseline.py"
BASELINE_SHA="bebbf6878a8e1824588f0be0ee6c452b6756f0f2b4dc2f6897815a7d2df0bf94"
CHECKER=ROOT/"tools/current_runtime/rankn_strided_chained_autograd_v1/recheck.py"
CHECKER_SHA="ba0689958936a70ccd7ac2ded4eb8ec8fbfe4eeee45cdc570912f4c4bbd2f95b"
SOURCE="ac218a0df6566a5c494a69177b67f2ba8577a3afc87cf0de744500f639d0396e"
NATIVE="0b6da32e72b22dff27b4251e06e5cbefc0301090546748c08956d0ee6517f531"
POPULATION="6c91b6643fadc12adbddef41cf4d6b24b890d66f177bfa82b3e721dab603d729"
OPCODE=60016
BAD_HEADER=(OPCODE,2,0,0,0,0,0,0)
def load(path,name,sha=None):
    raw=path.read_bytes()
    if sha is not None and hashlib.sha256(raw).hexdigest()!=sha:
        raise ValueError("complete frozen producer: "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if path.read_bytes()!=raw:
        raise ValueError("complete producer stable through import")
    return module
baseline=load(BASELINE,"chain2409_complete_baseline_source",BASELINE_SHA)
old,s,cases,reader=baseline.old,baseline.s,baseline.cases,baseline.reader
need=s.need
observer=load(HERE/"observer.py","chain2409_all_native_graph_words",
    "bfdb82eb40026f4437aad2e3de3ee55c460dfe1a2784d56de86d7b3fd637b5b8")
identity=baseline.identity
class Runner(old.Runner):
    def memory(self,label):
        return observer.Memory(self.owner(label)["bytes"])
def command(action,first=0,second=0,third=0):
    return (OPCODE,1,action,first,second,third,0,0)
def view_command(parent,geometry):
    words=[geometry["dtype"],len(geometry["shape"]),geometry["offset"],geometry["storage_elements"],
           *geometry["shape"],*geometry["strides"]]
    raw=struct.pack("<"+"Q"*len(words),*words)
    return command(1,parent,s.wire.Payload(raw),len(raw))
def bind(binary,report):
    need(identity(CHECKER)["sha256"]==CHECKER_SHA,"exact complete chained build reader")
    with tempfile.TemporaryDirectory(prefix="chain2409-whole-build-") as directory:
        output=Path(directory)/"proof.json"
        process=subprocess.run([sys.executable,"-I","-S","-B",str(CHECKER),"--build-report",str(report),
            "--source-sha256",SOURCE,"--native-sha256",NATIVE,"--output",str(output)],
            stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1800,check=False)
        need(process.returncode==0 and not process.stderr,("complete paired source and products",process.stderr.decode()))
        proof=json.loads(output.read_bytes())
    top=json.loads(report.read_bytes())
    need(top["functions"]==2409 and proof["source_sha256"]==SOURCE and proof["native_sha256"]==NATIVE
         and proof["status"]=="PASS_COMPLETE_STRIDED_CHAINED_AUTOGRAD_BUILD_RECORD_RECHECK"
         and binary.resolve()==Path(top["builds"]["native-first"]["path"])/"heptatorch"
         and identity(binary)["sha256"]==NATIVE,"exact new complete native image")
    need(proof["counts"]==dict(native_products=272,native_processes=88,
        coordinator_processes=4 if top["parent_mode"]=="provided_exact_2398" else 5),
        "both complete cold compiles and full original process census")
    return dict(functions=2409,source_sha256=SOURCE,native_sha256=NATIVE,
        paired_build_report=identity(report),complete_build_proof=proof)
def state(run,row,expected,leaf,views,seed,owned,public,label,differences):
    value=run.memory(label+":owner").state(leaf,views,seed,owned,public)
    differences.extend(observer.compare_state(value,expected,label))
    return value
def continuity(previous,current,actual_previous,actual_current,label):
    need(len(previous["views"])==len(current["views"])==len(actual_previous["views"])==len(actual_current["views"]),
         "same complete live view sequence across an observed backward or clear")
    for index in range(max(1,len(previous["views"]))):
        def one(value):
            return dict(leaf=value["leaf"],view=value["views"][index] if value["views"] else None,
                leaf_gradient=value["leaf_gradient"],seed=value["seed"])
        old.identity_continuity(one(previous),one(current),one(actual_previous),one(actual_current),
            label+":edge-"+str(index))
def execute_step(run,row,actual,index,leaf,views,seed,owned,previous,previous_actual,differences):
    label=row["id"]+":backward-"+str(index)
    before=state(run,row,actual["before"],leaf,views,seed,owned,owned,label+":before",differences)
    continuity(dict(previous,seed=None),dict(before,seed=None),dict(previous_actual,seed=None),
               dict(actual["before"],seed=None),label+":identities")
    op=command(2,views[-1],seed,int(row["retain_graph"][index]))
    run.call([op,BAD_HEADER],label+":whole-prefix-rollback",status=7)
    response=run.call([op],label+":execute")[0]
    need(response["value"]==1 and response["payload"]==b"" and actual["status"]=="success",
         "actual native graph backward and unchanged literal Torch success")
    after=state(run,row,actual["after"],leaf,views,seed,owned,owned,label+":after",differences)
    continuity(before,after,actual["before"],actual["after"],label+":live-identities")
    acquired=run.call([command(3,leaf),command(5,s.wire.reference(1)),command(6,s.wire.reference(1))],
        label+":actual-leaf-gradient-read")
    gradient=acquired[0]["value"]
    need(gradient and acquired[0]["payload"]==b"","native getter publishes only the graph-produced leaf gradient")
    old.check_wire(after["leaf_gradient"],gradient,acquired[1],acquired[2])
    memory=run.memory(label+":public-gradient-owner")
    memory.population([*owned,gradient],[*owned,gradient],include_gradients=True)
    value=memory.tensor(gradient)
    need(value["node"]==after["leaf_gradient"]["identity"]["tensor_impl"]
         and value["incarnation"]==after["leaf_gradient"]["native_identity"]["incarnation"],
         "getter retains the same actual gradient incarnation")
    run.call([command(7,gradient)],label+":release-public-gradient")
    run.call([command(5,gradient)],label+":stale-gradient",status=1)
    result=dict(index=index,retain_graph=row["retain_graph"][index],create_graph=False,
        before=before,after=after,native_status=0,public_gradient=gradient)
    previous,previous_actual=after,actual["after"]
    if index==row["clear_gradient_after_backward"]:
        run.call([command(4,leaf),BAD_HEADER],label+":clear-prefix-rollback",status=7)
        cleared=run.call([command(4,leaf)],label+":clear")[0]
        need(cleared["value"]==1 and cleared["payload"]==b"","clear the actual root gradient binding")
        value=state(run,row,actual["clear_gradient"]["after"],leaf,views,seed,owned,owned,label+":cleared",differences)
        result["clear_gradient"]=dict(native_status=0,after=value)
        previous,previous_actual=value,actual["clear_gradient"]["after"]
    return result,previous,previous_actual

def execute(run,row,actual):
    label=row["id"]
    need(actual["recipe"]==row and actual["actual_torch_executed"] is True
         and actual["outcome"]["status"]=="success","exact fixed actual source without a host gradient model")
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],label+":leaf")[0]["value"]
    seeds=[reply["value"] for reply in run.call([s.create(seed) for seed in row["seeds"]],label+":seeds")]
    owned=[leaf,*seeds]
    views,differences=[],[]
    initial=state(run,row,actual["initial"],leaf,views,None,owned,owned,label+":initial",differences)
    memory=run.memory(label+":seeds-before")
    memory.population(owned,owned)
    seeds_before=[memory.snapshot(seed,leaf) for seed in seeds]
    for value,expected in zip(seeds_before,actual["seeds_before"]):
        need(all(value[key]==expected[key] for key in observer.VALUES),"all complete unchanged original seed bytes")
    constructions=[]
    for index,(geometry,expected) in enumerate(zip(row["views"],actual["outcome"]["constructions"])):
        before=state(run,row,expected["before"],leaf,views,None,owned,owned,
            label+":construct-"+str(index)+":before",differences)
        create=view_command(leaf if not views else views[-1],geometry)
        run.call([create,BAD_HEADER],label+":construct-"+str(index)+":whole-prefix-rollback",status=7)
        replies=run.call([create,command(5,s.wire.reference(1)),command(6,s.wire.reference(1))],
            label+":construct-"+str(index))
        view=replies[0]["value"]
        need(view not in owned and replies[0]["payload"]==b"" and expected["status"]=="success",
             "fresh actual differentiable view with the original successful Torch outcome")
        views.append(view)
        owned.append(view)
        after=state(run,row,expected["after"],leaf,views,None,owned,owned,
            label+":construct-"+str(index)+":after",differences)
        old.check_wire(after["views"][-1],view,replies[1],replies[2])
        constructions.append(dict(index=index,before=before,after=after,native_status=0))
    need(len(constructions)==row["chain_depth"],"every fixed original chain edge constructed")
    constructed=state(run,row,actual["outcome"]["after_construct"],leaf,views,None,owned,owned,label+":constructed",differences)
    backward=[]
    previous,previous_actual=constructed,actual["outcome"]["after_construct"]
    for index,(seed,step) in enumerate(zip(seeds,actual["outcome"]["backward"])):
        value,previous,previous_actual=execute_step(run,row,step,index,leaf,views,seed,owned,
            previous,previous_actual,differences)
        backward.append(value)
    final=state(run,row,actual["final"],leaf,views,None,owned,owned,label+":final",differences)
    memory=run.memory(label+":seeds-after")
    memory.population(owned,owned,include_gradients=True)
    seeds_after=[memory.snapshot(seed,leaf) for seed in seeds]
    need(seeds_after==seeds_before,"all entire seed Tensor/Storage/Version/geometry Owners unchanged")
    run.call([command(4,leaf),*[command(7,view) for view in reversed(views)],command(7,leaf),
        *[(147,1,5,seed) for seed in seeds]],label+":release-all")
    run.memory(label+":reclaimed").population([],[])
    for index,view in enumerate(views):
        run.call([command(5,view)],label+":stale-view-"+str(index),status=1)
    return dict(id=label,recipe_sha256=cases.digest(row),actual_reference_sha256=cases.digest(actual),
        status="PASS_NATIVE_ACTUAL_CHAINED_AS_STRIDED_CASE" if not differences else "FAIL_NATIVE_ACTUAL_CHAINED_AS_STRIDED_CASE",
        initial=initial,constructions=constructions,after_construct=constructed,backward=backward,final=final,
        seeds_before=seeds_before,seeds_after=seeds_after,view_constructions=len(views),backward_calls=len(backward),
        gradient_clear_calls=1,complete_prefix_rollbacks=len(views)+5,stale_refusals=len(views)+4,
        actual_differences=differences,all_owners_reclaimed=True,native_opcode=60016,
        native_executed=True,actual_torch_executed_this_run=False)
def controls(run):
    row=cases.cases()[0]
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],"chain-controls:leaf")[0]["value"]
    seed=run.call([s.create(row["seeds"][0])],"chain-controls:seed")[0]["value"]
    refusals=[
        ("version-before-handle",BAD_HEADER,7),
        ("action0-before-handle",command(0),7),
        ("action8-before-handle",command(8),7),
        ("reserved-before-handle",(60016,1,1,0,0,0,1,0),7),
        ("retain-before-handle",command(2,0,0,2),7),
        ("missing-parent",view_command(0,row["views"][0]),1),
        ("noAD-parent",view_command(seed,row["views"][0]),7),
    ]
    for label,request,status in refusals:
        run.call([request],"chain-controls:"+label,status=status)
    views=[]
    for index in range(8):
        views.append(run.call([view_command(leaf if not views else views[-1],row["views"][0])],
            "chain-controls:edge-"+str(index))[0]["value"])
    run.memory("chain-controls:full-chain").population([leaf,seed,*views],[leaf,seed,*views])
    run.call([view_command(views[-1],row["views"][0])],"chain-controls:depth9-refusal",status=7)
    run.call([old.view_command(views[0],row["views"][0])],"chain-controls:old60015-still-refuses-chain",status=7)
    run.call([command(3,views[-1])],"chain-controls:nonleaf-grad-get-refusal",status=7)
    run.call([command(7,leaf),*[command(7,view) for view in views[:-1]]],
        "chain-controls:release-root-and-intermediate-public-handles")
    hidden=run.memory("chain-controls:all-private-graph-owners")
    hidden.population([leaf,seed,*views],[seed,views[-1]])
    need(all(hidden.tensor(token,require_public=False)["public_count"]==0 for token in [leaf,*views[:-1]]),
         "every intermediate and root survives only through exact native graph/base ownership")
    run.call([command(2,views[-1],seed,0),BAD_HEADER],"chain-controls:hidden-backward-prefix-rollback",status=7)
    run.call([command(2,views[-1],seed,0)],"chain-controls:hidden-backward")
    memory=run.memory("chain-controls:private-root-gradient")
    memory.population([leaf,seed,*views],[seed,views[-1]],include_gradients=True)
    need(memory.tensor(leaf,require_public=False)["bound_gradient_node"]>0,
         "actual backward traverses every private intermediate to bind the retained root gradient")
    run.call([command(3,leaf)],"chain-controls:private-root-not-public",status=1)
    run.call([command(7,views[-1]),(147,1,5,seed)],"chain-controls:release-final-chain-root")
    run.memory("chain-controls:all-reclaimed").population([],[])
    for index,token in enumerate([leaf,*views]):
        run.call([command(5,token)],"chain-controls:stale-"+str(index),status=1)
    leaf=run.call([s.create(row["leaf"]),(202,1,1,s.wire.reference(1))],"chain-controls:overlap-leaf")[0]["value"]
    overlap={**row["views"][0],"shape":[1,1,1,3,3],"strides":[0,0,0,1,1]}
    parent=run.call([view_command(leaf,overlap)],"chain-controls:overlapping-output")[0]["value"]
    run.call([view_command(parent,row["views"][0])],"chain-controls:overlapping-intermediate-refused",status=7)
    run.call([command(7,parent),command(7,leaf)],"chain-controls:overlap-release")
    run.memory("chain-controls:final-reclaimed").population([],[])
    return dict(header_and_noAD_refusals=len(refusals),depth_limit_refusals=1,
        old60015_chain_refusals=1,nonleaf_grad_get_refusals=1,overlapping_intermediate_refusals=1,
        private_root_get_refusals=1,stale_refusals=9,hidden_backward_calls=1,
        hidden_backward_prefix_rollbacks=1,all_intermediate_public_handles_released=True,
        root_and_intermediate_lifetime_verified=True,all_owners_reclaimed=True,
        actual_torch_control_execution=False,native_out_of_memory_executed=False)

def producer_paths():
    paths=set(baseline.producer_paths())
    paths.update((Path(__file__).resolve(),HERE/"observer.py",CHECKER))
    return sorted(paths)
def arguments(parser):
    baseline.arguments(parser)
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    arguments(parser)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated native graph qualification")
    binary,build_path,reference_dir=(p.resolve(strict=True) for p in (args.runtime,args.build_report,args.reference))
    build=bind(binary,build_path)
    recipes=cases.cases()
    need(len(recipes)==1032 and cases.digest(recipes)==POPULATION,"entire frozen original1032 population")
    actual,reference=reader.read(reference_dir,recipes)
    args.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        relative=path.relative_to(ROOT).as_posix()
        raw=path.read_bytes()
        sources[relative]=dict(bytes=len(raw),sha256=s.sha(raw))
        copy=args.output/"producer"/relative
        copy.parent.mkdir(parents=True,exist_ok=True)
        copy.write_bytes(raw)
        need(identity(copy)==sources[relative],"every complete actual native producer saved")
    sessions=[]
    def finish(run):
        run.finish()
        session=dict(directory=run.output.name,frames=run.calls,owner_observations=run.owners,
            rollback_frames=run.rollbacks,exit_code=run.session.exit_code,stdout_EOF=True,stderr_EOF=True,
            owner_storage=run.cas.report())
        sessions.append(session)
        return session
    directory=args.output/"original60015-controls"
    directory.mkdir()
    run=old.Runner(binary,directory,owner_cas=True)
    original_controls=old.controls(run)
    finish(run)
    directory=args.output/"new60016-controls"
    directory.mkdir()
    run=Runner(binary,directory,owner_cas=True)
    new_controls=controls(run)
    finish(run)
    counts=dict(cases_attempted=0,forward_success=0,view_constructions=0,backward_success=0,
        gradient_clear=0,prefix_rollbacks=0,stale_refusals=0,actual_mismatches=0,capture_failures=0)
    failures=[]
    with gzip.open(args.output/"cases.jsonl.gz","xb",compresslevel=3) as output:
        for index,(row,observed) in enumerate(zip(recipes,actual)):
            directory=args.output/("case-%04d"%index)
            directory.mkdir()
            run=Runner(binary,directory,owner_cas=True)
            counts["cases_attempted"]+=1
            try:
                result=execute(run,row,observed)
                counts["forward_success"]+=1
                for left,right in (("view_constructions","view_constructions"),("backward_success","backward_calls"),
                    ("gradient_clear","gradient_clear_calls"),("prefix_rollbacks","complete_prefix_rollbacks"),
                    ("stale_refusals","stale_refusals")):
                    counts[left]+=result[right]
                counts["actual_mismatches"]+=len(result["actual_differences"])
                if result["actual_differences"]:
                    failures.append(dict(id=row["id"],kind="actual-difference",differences=result["actual_differences"]))
            except BaseException as error:
                capture_error=None
                try:run.owner("unexpected-chain-failure-full-owner")
                except BaseException as capture:capture_error=repr(capture)
                result=dict(id=row["id"],status="FAIL_CHAIN_NATIVE_CAPTURE",error=repr(error),
                    traceback=traceback.format_exc(),recipe_sha256=cases.digest(row),
                    actual_reference_sha256=cases.digest(observed),owner_capture_error=capture_error)
                counts["capture_failures"]+=1
                failures.append(dict(id=row["id"],kind="capture-failure",error=repr(error),directory=directory.name))
            result.update(directory=directory.name,session=finish(run))
            output.write(cases.canonical(result)+b"\n")
            output.flush()
            if (index+1)%64==0 or index+1==len(recipes):
                print(json.dumps(dict(attempted=index+1,counts=counts)),flush=True)
    post=bind(binary,build_path)
    need(post==build and reader.read(reference_dir,recipes)[1]==reference,"entire original image and actual oracle unchanged")
    need(all(identity(ROOT/path)==pin for path,pin in sources.items()),"every original semantic producer unchanged")
    required=dict(cases_attempted=1032,forward_success=1032,view_constructions=2316,backward_success=4128,
        gradient_clear=1032,prefix_rollbacks=7476,stale_refusals=6444,actual_mismatches=0,capture_failures=0)
    result=dict(schema="heptatorch.chained-as-strided2409.native.v1",
        status="PASS_NATIVE_ACTUAL_CHAINED_AS_STRIDED1032" if counts==required and not failures else "FAIL_NATIVE_ACTUAL_CHAINED_AS_STRIDED1032",
        population_sha256=POPULATION,counts=counts,required_counts=required,build=build,post_execution_build=post,
        reference=reference,sources=sources,original60015_controls=original_controls,new60016_controls=new_controls,
        sessions=sessions,failures=failures,complete_cases=identity(args.output/"cases.jsonl.gz"),
        frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owner_observations"] for x in sessions),
        rollback_frames=sum(x["rollback_frames"] for x in sessions),complete_population_attempted=True,
        observer_derivation=observer.DERIVATION,old2398_baseline_source=identity(BASELINE),
        native_executed=True,actual_torch_differential=True,actual_torch_executed_this_run=False,
        host_tensor_arithmetic=False,actual_population_or_predicates_changed=False,
        dtype_ids=[0],ranks=[5,64],maximum_view_depth=8,intermediate_contiguous_inputs_only=True,
        overlapping_intermediate_inputs=False,retained_nonleaf_gradient=False,create_graph=False,
        native_out_of_memory_executed=False,entire_original2088_regression_executed=False,
        parent_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","frames","owner_observations","rollback_frames")}),flush=True)
    need(result["status"]=="PASS_NATIVE_ACTUAL_CHAINED_AS_STRIDED1032","all complete original actual cases agree")
if __name__=="__main__":
    main()
