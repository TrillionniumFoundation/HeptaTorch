#!/usr/bin/env python3
"""Exercise unchanged old endpoint refusals and real new private graph lifetimes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("layout2436_cross_endpoint_native",HERE/"native.py")
native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
need,s=native.need,native.s

def setup(run,row,label):
    leaf=run.call([s.create(row["leaf"])],label+":plain-leaf")[0]["value"]
    run.alias=None
    if row["mutation"] is not None:
        run.alias=run.call([native.alias_command(leaf,row["leaf"])],label+":detached-alias")[0]["value"]
    run.call([(202,1,1,leaf)],label+":requires-grad")
    seeds=[x["value"] for x in run.call([s.create(x) for x in row["seeds"]],label+":literal-seeds")]
    return leaf,seeds,[leaf,*([] if run.alias is None else [run.alias]),*seeds]

def compare_gradient(memory,leaf,expected,label):
    node=memory.tensor(leaf,require_public=False)
    gradient_node=memory.node(node["bound_gradient_node"])
    value=memory.snapshot(gradient_node[24],leaf,require_public=False)
    need(all(value[key]==expected[key] for key in (*native.observer.VALUES,"torch_dtype","shares_storage")),
         (label,"every actual physical/logical gradient word and geometry"))
    need(all(value["identity"][key]==expected["identity"][key] for key in native.observer.FLAGS),
         (label,"every original actual gradient metadata flag"))
    return value

def cross_case(run,row,actual):
    label="cross-endpoint:"+row["id"]
    leaf,seeds,owned=setup(run,row,label);views=[];differences=[]
    initial=native.state(run,row,actual["initial"],leaf,views,None,owned,owned,label+":initial",differences)
    constructions=[]
    for i,geometry in enumerate(row["views"]):
        replies=run.call([native.view_command(leaf if not views else views[-1],geometry),
            native.command(5,s.wire.reference(1)),native.command(6,s.wire.reference(1))],
            label+":construct-"+str(i))
        view=replies[0]["value"];views.append(view);owned.append(view)
        value=native.state(run,row,actual["outcome"]["constructions"][i]["after"],
            leaf,views,None,owned,owned,label+":constructed-"+str(i),differences)
        native.base.old.check_wire(value["views"][-1],view,replies[1],replies[2])
        constructions.append(value)
    fixed=native.state(run,row,actual["outcome"]["after_construct"],leaf,views,None,owned,owned,label+":before-old-requests",differences)
    refusals=[]
    for opcode in (60015,60016):
        if opcode==60016 and row["profile"]=="empty-intermediate":
            continue
        for retain in (0,1):
            request=(opcode,1,2,views[-1],seeds[0],retain,0,0)
            run.call([request],label+":old-"+str(opcode)+":retain-"+str(retain),status=7)
            run.call([native.view_command(views[0],row["views"][-1]),request],
                label+":branch-prefix-old-"+str(opcode)+":retain-"+str(retain),status=7)
            refusals.append(dict(opcode=opcode,retain_graph=retain,direct_status=7,whole_branch_prefix_status=7))
    for opcode in (60015,60016):
        replies=run.call([(opcode,1,5,views[-1],0,0,0,0),(opcode,1,6,views[-1],0,0,0,0)],
            label+":shared-readers-"+str(opcode))
        native.base.old.check_wire(fixed["views"][-1],views[-1],*replies)
    after=native.state(run,row,actual["outcome"]["after_construct"],leaf,views,None,owned,owned,
        label+":after-old-requests",differences)
    need(after==fixed,"old refusals and metadata readers neither change nor retain the new graph")
    previous,expected=after,actual["outcome"]["after_construct"]
    if row["mutation"] is not None:
        run.call([(204,1,2,run.alias,2,9,0,0)],label+":shared-version-fill9")
        previous=native.state(run,row,actual["outcome"]["mutation"]["after"],leaf,views,None,owned,owned,
            label+":after-mutation",differences)
        expected=actual["outcome"]["mutation"]["after"]
    backward,_,_=native.execute_step(run,row,actual["outcome"]["backward"][0],0,leaf,views,seeds[0],owned,
        previous,expected,differences)
    need(not differences,("unaltered actual Torch states and first backward after old refusals",differences))
    run.call([native.command(4,leaf),*[native.command(7,view) for view in reversed(views)],
        native.command(7,leaf),*([] if run.alias is None else [(147,1,5,run.alias)]),
        *[(147,1,5,seed) for seed in seeds]],label+":release-all")
    run.memory(label+":all-reclaimed").population([],[])
    return dict(id=row["id"],initial=initial,constructions=constructions,old_refusals=refusals,
        complete_old_refusal_frames=2*len(refusals),complete_branch_prefixes=len(refusals),
        metadata_reader_endpoints=[60015,60016],after_old_requests=after,actual_backward=backward,
        all_owners_reclaimed=True,actual_differences=differences,
        old60016_empty_contiguous_intermediate_not_misclassified=row["profile"]=="empty-intermediate")

def private_branch(run,row,actual):
    label="private-branch:"+row["id"]
    leaf,seeds,owned=setup(run,row,label)
    parent=run.call([native.view_command(leaf,row["views"][0])],label+":parent")[0]["value"]
    first,second=[x["value"] for x in run.call([
        native.view_command(parent,row["views"][-1]),native.view_command(parent,row["views"][-1])],
        label+":two-real-children")]
    owned.extend([parent,first,second])
    run.memory(label+":all-public").population(owned,owned)
    if row["mutation"] is not None:
        run.call([(204,1,2,run.alias,2,9,0,0)],label+":shared-version-fill9")
    run.call([native.command(7,leaf),native.command(7,parent)],label+":drop-root-and-parent-public")
    public=[x for x in owned if x not in (leaf,parent)]
    memory=run.memory(label+":private-root-and-parent");memory.population(owned,public)
    need(memory.tensor(leaf,require_public=False)["public_count"]==0
         and memory.tensor(parent,require_public=False)["public_count"]==0,
         "true root and intermediate survive only through native graph/base owners")
    snapshots=[]
    for index,view in enumerate((first,second)):
        op=native.command(2,view,seeds[index],0)
        run.call([op,native.BAD_HEADER],label+":backward-"+str(index)+":complete-prefix-rollback",status=7)
        run.call([op],label+":backward-"+str(index))
        if index==1 and row["mutation"] is not None:
            owned.remove(parent)
        memory=run.memory(label+":backward-"+str(index)+":whole-owner")
        memory.population(owned,public,include_gradients=True)
        snapshots.append(compare_gradient(memory,leaf,actual["outcome"]["backward"][index]["after"]["leaf_gradient"],
            label+":backward-"+str(index)))
        if index==0:
            run.call([native.command(7,first)],label+":drop-first-branch")
            owned.remove(first);public.remove(first)
            run.memory(label+":second-branch-still-live").population(owned,public,include_gradients=True)
    run.call([native.command(3,leaf)],label+":private-root-get-refused",status=1)
    run.call([native.command(7,second)],label+":drop-final-branch")
    remainder=[*seeds,*([] if run.alias is None else [run.alias])]
    run.memory(label+":entire-ad-graph-reclaimed").population(remainder,remainder)
    run.call([*[(147,1,5,seed) for seed in seeds],*([] if run.alias is None else [(147,1,5,run.alias)])],
        label+":release-seeds-and-alias")
    run.memory(label+":all-reclaimed").population([],[])
    for i,token in enumerate((leaf,parent,first,second)):
        run.call([native.command(5,token)],label+":all-stale-"+str(i),status=1)
    return dict(id=row["id"],shared_version_mutated=row["mutation"] is not None,
        real_branch_backward_calls=2,complete_backward_prefix_rollbacks=2,
        actual_leaf_gradient_snapshots=snapshots,private_root_get_refusals=1,stale_refusals=4,
        two_real_children=True,all_public_root_and_parent_handles_released=True,
        all_owners_reclaimed=True,host_gradient_model=False)

def producer_paths():
    return sorted(set(native.producer_paths())|{Path(__file__).resolve()})

def main():
    import traceback
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    native.arguments(parser);args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated exact cross-endpoint and private-lifetime controls")
    binary,build_path,reference_path=(x.resolve(strict=True) for x in (args.runtime,args.build_report,args.reference))
    build=native.bind(binary,build_path)
    recipes=native.cases.cases();actual,reference=native.reader.read(reference_path,recipes)
    need(len(recipes)==1692 and native.cases.digest(recipes)==native.POPULATION,"whole unchanged actual population")
    args.output.mkdir(parents=True,exist_ok=False)
    sources={}
    for path in producer_paths():
        relative=path.relative_to(native.ROOT).as_posix()
        raw=path.read_bytes();sources[relative]=dict(bytes=len(raw),sha256=s.sha(raw))
        copied=args.output/"producer"/relative;copied.parent.mkdir(parents=True,exist_ok=True);copied.write_bytes(raw)
        need(native.identity(copied)==sources[relative],"every complete actual control producer preserved")
    plan=[("cross-%02d"%i,cross_case,i) for i in range(24)]
    plan.extend([("private-branch-v0",private_branch,10),("private-branch-v1",private_branch,11)])
    results=[];failures=[]
    for name,execute,index in plan:
        directory=args.output/name;directory.mkdir()
        run=native.Runner(binary,directory,owner_cas=True)
        try:
            value=execute(run,recipes[index],actual[index])
            value.update(status="PASS_REAL_NATIVE_CROSS_ENDPOINT_OR_PRIVATE_BRANCH",case_index=index)
        except BaseException as error:
            capture_error=None
            try:run.owner("unexpected-control-full-owner")
            except BaseException as capture:capture_error=repr(capture)
            value=dict(status="FAIL_REAL_NATIVE_CROSS_ENDPOINT_OR_PRIVATE_BRANCH",case_index=index,
                error=repr(error),traceback=traceback.format_exc(),owner_capture_error=capture_error)
            failures.append(dict(directory=name,error=repr(error)))
        run.finish()
        session=dict(directory=name,frames=run.calls,owner_observations=run.owners,rollback_frames=run.rollbacks,
            exit_code=run.session.exit_code,stdout_EOF=True,stderr_EOF=True,owner_storage=run.cas.report())
        value["session"]=session
        (directory/"result.json").write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
        results.append(value)
        print(json.dumps(dict(directory=name,status=value["status"],error=value.get("error"))),flush=True)
    post=native.bind(binary,build_path)
    need(post==build and native.reader.read(reference_path,recipes)[1]==reference,"complete source/products/oracle unchanged")
    need(all(native.identity(native.ROOT/name)==pin for name,pin in sources.items()),"all original control sources unchanged")
    counts=dict(cross_endpoint_cases=24,private_branch_cases=2,
        old_backward_refusal_frames=sum(x.get("complete_old_refusal_frames",0) for x in results),
        branch_prefix_refusals=sum(x.get("complete_branch_prefixes",0) for x in results),
        private_branch_backward_calls=sum(x.get("real_branch_backward_calls",0) for x in results),
        all_reclaimed=sum(x.get("all_owners_reclaimed",False) for x in results),
        failures=len(failures))
    expected=dict(cross_endpoint_cases=24,private_branch_cases=2,old_backward_refusal_frames=184,
        branch_prefix_refusals=92,private_branch_backward_calls=4,all_reclaimed=26,failures=0)
    report=dict(schema="heptatorch.chained-layout2436.cross-endpoints-private-lifetimes.v1",
        status="PASS_NATIVE2436_OLD_ENDPOINTS_AND_PRIVATE_BRANCHES" if counts==expected else "FAIL_NATIVE2436_CROSS_ENDPOINT_OR_PRIVATE_BRANCH",
        counts=counts,required_counts=expected,results=results,failures=failures,build=build,
        post_execution_build=post,reference=reference,population_sha256=native.POPULATION,sources=sources,
        frames=sum(x["session"]["frames"] for x in results),
        owner_observations=sum(x["session"]["owner_observations"] for x in results),
        rollback_frames=sum(x["session"]["rollback_frames"] for x in results),
        old60015_old60016_backward_admission_executed=True,all_failed_frames_complete_owner_pointer_compared=True,
        private_shared_version_rebase_executed=True,actual_original_gradients_compared=True,
        host_tensor_arithmetic=False,native_executed=True,torch_executed_this_run=False,full1692_qualified=False)
    (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=report["status"],counts=counts)),flush=True)
    need(counts==expected,"all original endpoint and private branch controls actually pass")

if __name__=="__main__":
    main()
