#!/usr/bin/env python3
"""Exercise actual60021-to60020 graphs and strict reverse-direction refusals."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback

HERE = Path(__file__).resolve().parent
ACCEPTED = [f"view-r{rank:02d}-d{depth}-transpose-m{mode}"
            for rank in (5,64) for depth in (1,2,8) for mode in (0,1)]
EXPANDED = [f"view-r{rank:02d}-d1-{profile}-m0"
            for rank in (5,64) for profile in ("transpose", "zero-row", "positive-overlap")]
COPY_BASE = [f"direct-r{rank:02d}-m{mode}" for rank in (5,64) for mode in (0,1)]


def expanded_refusal(n, run, row):
    label = "expanded-refusal:" + row["id"]
    leaf = run.call([n.s.create(row["leaf"]), (202,1,1,n.s.wire.reference(1))], label+":leaf")[0]["value"]
    geometry = row["views"][0]
    first = run.call([n.view_command(leaf, geometry)], label+":first-layout-view")[0]["value"]
    second = run.call([n.view_command(first, geometry)], label+":expanded-layout-view")[0]["value"]
    owned = [leaf,first,second]
    memory = run.memory(label+":whole-graph")
    memory.population(owned,owned)
    intermediate = memory.snapshot(first,leaf)
    dense = n.cases.strides(intermediate["shape"])
    n.s.need(any(size>1 and step!=wanted for size,step,wanted in
                 zip(intermediate["shape"],intermediate["strides"],dense)),
             "actual decoded noncontiguous intermediate geometry")
    source = memory.snapshot(second,leaf)
    replies = run.call([(60021,1,5,second,0,0,0,0),(60021,1,6,second,0,0,0,0)], label+":read-layout-source")
    n.check_wire(source,*replies)
    run.call([n.command(1,second)], label+":clone-refused",status=7)
    run.call([n.view_command(first,geometry),n.command(1,n.s.wire.reference(1))],
             label+":new-layout-prefix-rolled-back",status=7)
    old_view = (60016,*n.view_command(first,geometry)[1:])
    run.call([old_view], label+":old-chain-admission-stays-strict",status=7)
    after = run.memory(label+":unchanged-graph")
    after.population(owned,owned)
    n.s.need(after.snapshot(second,leaf)==source, "refusal preserves every source descriptor/Storage/Version field")
    run.call([(60021,1,7,second,0,0,0,0),(60021,1,7,first,0,0,0,0),n.command(7,leaf)], label+":release")
    run.memory(label+":reclaimed").population([],[])
    return dict(id=row["id"],status="PASS_EXPANDED_INTERMEDIATE_REFUSED",protocol_refusals=3,
                complete_owner_rollback=True,all_owners_reclaimed=True)


def copy_base_refusal(n, run, row, actual):
    label = "copy-base-refusal:" + row["id"]
    leaf = run.call([n.s.create(row["leaf"]),(202,1,1,n.s.wire.reference(1))],label+":leaf")[0]["value"]
    copied = run.call([n.command(1,leaf,row["format"])],label+":copy")[0]["value"]
    owned=[leaf,copied]
    before=n.checked(run,row,actual,["after_construct"],leaf,[],copied,None,owned,owned,label+":actual-copy")
    value=before["copy"]
    geometry=dict(dtype=0,shape=value["shape"],strides=value["strides"],offset=value["offset"],
                  storage_elements=value["storage_bytes"]//4)
    run.call([n.view_command(copied,geometry)],label+":copy-view-base-refused",status=7)
    run.call([n.command(1,leaf,row["format"]),n.view_command(n.s.wire.reference(1),geometry)],
             label+":new-copy-prefix-rolled-back",status=7)
    after=n.checked(run,row,actual,["after_construct"],leaf,[],copied,None,owned,owned,label+":unchanged-copy")
    n.s.need(before==after,"all actual copy state identities and values unchanged across reverse-direction refusal")
    run.call([n.command(7,copied),n.command(7,leaf)],label+":release")
    run.memory(label+":reclaimed").population([],[])
    return dict(id=row["id"],status="PASS_COPY_AS_LAYOUT_BASE_REFUSED",protocol_refusals=2,
                complete_owner_rollback=True,all_owners_reclaimed=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("binary","build-report","parent-source","original-parent","logical-parent",
                 "layout-original-parent","reference","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--expected-source-sha256",required=True)
    parser.add_argument("--expected-parent-sha256",default="3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6")
    args=parser.parse_args()
    spec=importlib.util.spec_from_file_location("clone_cross_composed_admission",HERE/"admission.py")
    admission=importlib.util.module_from_spec(spec);spec.loader.exec_module(admission)
    n=admission.runner(args.original_parent,args.logical_parent,args.layout_original_parent)
    n.s.need(__debug__,"original assertions remain enabled")
    rows,observed,reference=n.read_reference(args.reference)
    recipes={row["id"]:row for row in rows};actuals={row["id"]:row for row in observed}
    n.s.need(len(ACCEPTED)==12 and len(EXPANDED)==6 and len(COPY_BASE)==4
             and all(name in recipes for name in ACCEPTED+EXPANDED+COPY_BASE),"complete fixed cross-entry population")
    original_view_command=n.view_command

    def layout_view(handle,geometry):
        old=original_view_command(handle,geometry)
        n.s.need(old[0]==60016,"unchanged inherited view wire encoding")
        return (60021,*old[1:])

    n.view_command=layout_view
    before=admission.inventory()
    bind_args=(args.build_report,args.binary,args.expected_source_sha256,args.parent_source,
               args.expected_parent_sha256,args.original_parent,args.logical_parent,args.layout_original_parent)
    bound=admission.bind(*bind_args)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"inputs.json").write_text(json.dumps(dict(build=bound,source_files=before,
        reference=reference,populations=dict(accepted=ACCEPTED,expanded=EXPANDED,copy_base=COPY_BASE),
        original_gate_derivation=n.COMPOSED_GATE_DERIVATION,view_encoding_change=dict(before=60016,after=60021,
        payload_geometry_and_all_other_words_unchanged=True)),sort_keys=True,indent=2)+"\n")
    active=None; sessions=[];accepted=[];expanded=[];copy_base=[]

    def start(label):
        nonlocal active
        path=args.output/label;path.mkdir()
        active=n.Runner(args.binary,path,owner_cas=True)

    def finish():
        nonlocal active
        run=active;run.finish();active=None
        n.s.need(run.session.exit_code==0,"cross-entry native child exits cleanly")
        replay=n.replay(run.output,actuals)
        sessions.append(dict(directory=run.output.name,frames=run.calls,owners=run.owners,
            rollback_frames=run.rollbacks,exit_code=0,stdout_EOF=True,stderr_EOF=True,
            owner_storage=run.cas.report(),independent_replay=replay))

    try:
        for index,name in enumerate(ACCEPTED):
            start("accepted-"+str(index).zfill(2))
            accepted.append(n.execute(active,recipes[name],actuals[name]));finish()
        start("expanded-refusals")
        for name in EXPANDED:expanded.append(expanded_refusal(n,active,recipes[name]))
        finish()
        start("copy-base-refusals")
        for name in COPY_BASE:copy_base.append(copy_base_refusal(n,active,recipes[name],actuals[name]))
        finish()
        after=admission.bind(*bind_args)
        n.s.need(after==bound and admission.inventory()==before and n.read_reference(args.reference)[2]==reference,
                 "every complete build, source and actual reference remains unchanged")
        report=dict(schema="heptatorch.rankn-clone-composed.cross-entry.v1",
            status="PASS_ACTUAL_CLONE_LAYOUT_CROSS_ENTRY",build=bound,post_execution_build=after,
            source_files=before,reference=reference,accepted=accepted,expanded_refusals=expanded,
            copy_base_refusals=copy_base,sessions=sessions,accepted_cases=len(accepted),
            actual_backward_calls=4*len(accepted),protocol_refusals=sum(x["protocol_refusals"] for x in expanded+copy_base),
            frames=sum(x["frames"] for x in sessions),owner_observations=sum(x["owners"] for x in sessions),
            raw_states_replayed=sum(x["independent_replay"]["actual_states"] for x in sessions),
            only_view_constructor_opcode_changed=True,geometry_and_values_unchanged=True,
            numerical_predicate_edits=False,owner_predicate_edits=False,native_executed=True,
            actual_torch_reference=True,generalized_layout_source_admission=False,copy_as_view_base=False,
            ancestor_qualification_transferred=False,full_pytorch_rewrite_complete=False)
        (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
        print(json.dumps({k:report[k] for k in ("status","accepted_cases","actual_backward_calls","protocol_refusals","frames","owner_observations","raw_states_replayed")}))
    except BaseException:
        failure=traceback.format_exc();cleanup=None
        if active is not None:
            try:active.owner("failure-owner");active.finish()
            except BaseException as error:cleanup=repr(error)
        (args.output/"failure.json").write_text(json.dumps(dict(status="FAIL_CLONE_LAYOUT_CROSS_ENTRY",
            traceback=failure,cleanup_error=cleanup,build=bound,source_files=before,sessions=sessions,
            accepted=accepted,expanded_refusals=expanded,copy_base_refusals=copy_base),sort_keys=True,indent=2)+"\n")
        raise


if __name__=="__main__":
    main()
