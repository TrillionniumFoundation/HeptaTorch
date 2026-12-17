"""Bind the actual reordered300 run without inventing a new historical process."""
import contextlib
import json
from pathlib import Path
import sys
import types

SOURCE_INDEX="dcc4e9bac22e90aee294a49585501c669cfc388a3b055c7c3ae6a50b7811f2cf"
ORIGINAL_ROOT=Path("/data/heptatorch-generator59-desktop-r3-v5/execution-v5/actual-original59")
SOURCE_ROOT=Path("/data/heptatorch-generator59-reordered300-r3-v1/source")
SUITE_ROOT=SOURCE_ROOT.parent/"execution-v1"
PROJECT=Path("/data/heptatorch-generator59-desktop-r3-v1/execution-v1/checkouts/project")
SUPPORT=Path("/data/heptatorch-generator59-desktop-r3-v5/execution-v5/checkouts/support")
UPSTREAM=Path("/data/heptatorch-generator59-desktop-r3-v5/execution-v5/checkouts/hepta")
POLICY="only-full51-reordered-session-300s-v1"
SUITE_SHA="17132f3452310943be840fa4b86d8df657bd9b160dd78f0782b1566ef8049d8e"
NATIVE_SHA="ee32e0bea39970f6fc9715f83584432f50806ad05e414bc1ef541daa03c0d268"
PURE_SHA="0b9cff7ca8412ac91a2d293999f77fe2bbb25b72182080a0f75919361d4e16e4"
PRIOR_SHA="e2cefb21952e80393baa53eea20ddad458789e6413b5d862f61e6150496b8981"

@contextlib.contextmanager
def producers(S,modules,inputs):
    names=("support","stage","resource_budget","native59")
    previous={name:sys.modules.get(name) for name in names}
    try:
        sys.modules["support"]=S
        sys.modules["stage"]=modules["stage"]
        E=S.module(SOURCE_ROOT/"resource_budget.py","actual59_resource_source_binding",inputs)
        sys.modules["resource_budget"]=E
        N=S.module(SOURCE_ROOT/"native59.py","actual59_resource_native_reader",inputs)
        sys.modules["native59"]=N
        P=S.module(SOURCE_ROOT/"pure59.py","actual59_resource_pure_reader",inputs)
        R=S.module(SOURCE_ROOT/"resume.py","actual59_resource_original_prior_reader",inputs)
        yield E,N,P,R
    finally:
        for name,value in previous.items():
            if value is None:sys.modules.pop(name,None)
            else:sys.modules[name]=value

def read(here,args,C,S,modules,inputs,authority_sha):
    S.need(args.abi_suite==SUITE_ROOT,"the one explicit actual reordered300 suite")
    failed_raw=inputs.bind(Path("/data/heptatorch-generator37-resource300-r3-v4/source-preflight-v1/report.json"),
      "1bb2e41e6b5d95f1c94508f88538f50166c3b13d3abf2860c5698550a09e5528")
    failed=json.loads(failed_raw)
    S.need(failed["status"]=="FAIL" and failed["source_only"] is True
      and failed["native_executed"] is False and failed["original37_executed"] is False,
      "the previous source provenance comparison failure remains unmodified")
    suite_raw=inputs.bind(SUITE_ROOT/"report.json",SUITE_SHA);suite=json.loads(suite_raw)
    S.need(suite["schema"]=="heptatorch.workspace32.desktop59.reordered300-resume.v1"
      and suite["status"]=="PASS_ORIGINAL59_AND_PURE_WITH_ONLY_REORDERED300_BUDGET"
      and suite["error"] is None and suite["source_only"] is False
      and suite["native_executed"] is True and suite["Torch_executed"] is False
      and suite["original131_qualified"] is False and suite["original35_qualified"] is False
      and suite["original_30_second_execution_qualified"] is False
      and suite["previous_failure_reclassified"] is False
      and suite["new_bootstrap_or_cold_processes_started"] is False
      and suite["Git_ref_modified"] is False
      and suite["retained_original_cold_pair_revalidated"] is True
      and suite["independent_zero_process_replay"] is True
      and suite["resource_budget_policy"]==POLICY,
      "complete actual successor scope; the original failed execution stays failed")
    for key,value in (("original59_cases",59),("actual_tool_and_probe_processes",71),
                      ("persistent_frames",5),("complete_Owner_endpoints",10)):
        S.need(suite[key]==value,"complete actual59 denominator: "+key)
    H=S.module(Path(here)/"h_authority.py","actual59_complete_durable_authority",inputs,authority_sha)
    outer=H.read(S,inputs,args.abi_authority,SUITE_ROOT,suite)
    expected=["/usr/bin/python3","-I","-S","-B",str(SOURCE_ROOT/"resume.py"),
      "--original-root",str(ORIGINAL_ROOT),"--project",str(PROJECT),
      "--support",str(SUPPORT),"--upstream",str(UPSTREAM),
      "--output",str(SUITE_ROOT),"--source-manifest-sha256",SOURCE_INDEX]
    S.need(outer["argv"]==expected,"entire real actual59 outer argv, with no substituted original argument")
    actual=types.SimpleNamespace(original_root=ORIGINAL_ROOT,project=PROJECT,
      support=SUPPORT,upstream=UPSTREAM,capsule=ORIGINAL_ROOT/"common2662",
      stage=ORIGINAL_ROOT/"source-stage",first=ORIGINAL_ROOT/"abi-first",
      second=ORIGINAL_ROOT/"abi-second",toolchain=ORIGINAL_ROOT/"toolchain",
      records=SUITE_ROOT/"native59",output=SUITE_ROOT,
      source_manifest_sha256=SOURCE_INDEX)
    with producers(S,modules,inputs) as (E,N,P,R):
        policy=E.bind_sources(S,actual,inputs)
        S.need(policy==suite["source_policy"],"same complete17 actual resource successor sources and whole inverses")
        P.full_inputs(suite["inputs"],inputs)
        prior_raw=inputs.bind(SUITE_ROOT/"complete-original-prior.json",PRIOR_SHA)
        prior=json.loads(prior_raw)
        S.need(S.pin(prior_raw)==suite["prior"] and R.prior_complete(actual,inputs)==prior,
          "complete old failed report,71 original streams,12 actual bootstrap phases and425/108/53 cold pair")
        S.need(prior["original30s_status"]=="FAIL" and prior["previous_failure_reclassified"] is False
          and prior["original_bootstrap_phases"]==12 and prior["original_capacity_controls"]==16
          and prior["actual_original_ABI_processes"]==20
          and prior["complete_ABI_inputs"]==425 and prior["complete_ABI_artifacts"]==108
          and prior["identical_nonreport_artifact_pairs"]==53,"all fixed original build denominators retained")
        S.need([row["name"] for row in suite["stages"]]==["native59","pure59"],"exact two actual successor stages")
        pids=[];observed_parents=[]
        common=[]
        for name in ("support","capsule","stage","first","second","upstream","toolchain","project"):
            common.extend(["--"+name,str(getattr(actual,name))])
        common.extend(["--source-manifest-sha256",SOURCE_INDEX])
        python=str(Path(outer["argv"][0]).resolve(strict=True));inputs.bind(python)
        for index,row in enumerate(suite["stages"]):
            label=row["name"];directory=SUITE_ROOT/"processes"/label
            extra=[] if index==0 else ["--records",str(actual.records)]
            command=[python,"-I","-S","-B",str(SOURCE_ROOT/(label+".py")),*common,*extra,
                     "--output",str(SUITE_ROOT/label)]
            request=dict(argv=command,cwd=str(PROJECT),timeout_seconds=3600)
            S.need(Path(row["directory"])==directory and row["request"]==request,
              "entire actual source request, cwd, fixed real flags and arguments")
            receipt=C.process(S,directory,inputs,command)
            S.need(receipt==row["receipt"]
              and json.loads(inputs.bind(directory/"request.json"))==request
              and receipt["stderr_bytes"]==0 and not receipt.get("timed_out")
              and not receipt.get("execution_error"),"entire original36e actual process and both EOF")
            R.actual_receipt(directory,request,receipt,inputs)
            pids.append(receipt["pid"])
            root_rows=[p for p in receipt["tracked_processes"] if p["pid"]==receipt["pid"]]
            S.need(len(root_rows)==1 and type(root_rows[0]["ppid"]) is int
              and root_rows[0]["ppid"]>0,"actual supervisor's recorded child-parent observation")
            observed_parents.append(root_rows[0]["ppid"])
        S.need(len(set(pids))==2 and len(set(observed_parents))==1
          and observed_parents[0] not in pids,"distinct native/pure PIDs with the same observed parent")
        before=N.whole_pair(actual,inputs)
        source=modules["stage"].verify_stage(actual.stage,actual.support,actual.capsule,inputs)
        native_raw=inputs.bind(actual.records/"report.json",NATIVE_SHA);native=json.loads(native_raw)
        pure_raw=inputs.bind(SUITE_ROOT/"pure59/report.json",PURE_SHA);pure=json.loads(pure_raw)
        S.need(native["schema"]=="heptatorch.common2662.workspace32.original59.reordered300.v1"
          and native["status"]=="PASS_ORIGINAL59_NUMERICS_WITH_EXPLICIT_REORDERED300_BUDGET"
          and pure["schema"]=="heptatorch.common2662.workspace32.original59.pure.reordered300.v1"
          and pure["status"]=="PASS_ALL_ORIGINAL59_ASSERTIONS_AND_OWNER_REPLAY_REORDERED300"
          and native["cases"]==pure["cases"]==59 and native["error"] is pure["error"] is None
          and native["source_sha256"]==S.SOURCE and native["native_sha256"]==S.IMAGE
          and native["native_executed"] is True and native["Torch_executed"] is False
          and pure["native_executed"] is False and pure["Torch_executed"] is False
          and native["resource_budget_policy"]==pure["resource_budget_policy"]==POLICY
          and native["original_30_second_execution_qualified"] is False
          and pure["original_30_second_execution_qualified"] is False
          and native["original131_qualified"] is pure["original131_qualified"] is False
          and native["original35_qualified"] is pure["original35_qualified"] is False
          and native["persistent_frames"]==pure["persistent_frames"]==5
          and native["complete_Owner_endpoints"]==pure["complete_Owner_endpoints"]==10
          and pure["native_report"]==S.pin(native_raw)==suite["native_report"]
          and S.pin(pure_raw)==suite["pure_report"],
          "same whole native59/pure reports, exact image and bounded execution scope")
        P.full_inputs(native["inputs"],inputs);P.full_inputs(pure["inputs"],inputs)
        group=native["groups"]["entry59"]
        S.need(group["status"]=="PASS" and group["cases"]==59 and group["error"] is None
          and json.loads(inputs.bind(actual.records/"entry59/report.json"))==group,
          "entire unchanged original59 subgroup")
        with S.fixture_modules(actual.support,inputs):
            reader=S.module(actual.support/"tests/current_runtime_generator131.py",
              "unchanged_complete_resource59_raw_reader",inputs,S.ORIGINAL_READER)
            with E.qualifier_modules(S,actual.stage/"qualifier",inputs) as originals:
                tools=N.checked_tools(group,inputs)
                budget=E.checked_budget(S,group["tool_and_probe_processes"])
                for row in group["tool_and_probe_processes"]:reader.process_row(row,inputs)
                frames=reader.children(actual.records/"entry59/native",group["native_children"],
                  originals["observe"],None,[S.IMAGE,group["actual_current51_reordered_image_sha256"]],inputs)
                S.need(frames==5,"all five actual59 frames and ten complete Owner endpoints")
                P.full_links(actual,group,originals,inputs)
        S.need(N.native_inventory(actual.records/"entry59",inputs)==native["native_inventory"]
          and len(native["native_inventory"])==pure["all_complete_native_evidence_files"],
          "every native59 file and original mode independently reread")
        for path in (actual.records/"complete-pair-before.json",actual.records/"complete-pair-after.json",
                     SUITE_ROOT/"pure59/complete-pair.json"):
            S.need(json.loads(inputs.bind(path))==before,"entire recorded before/after/pure cold pair equals fresh re-read")
        after=N.whole_pair(actual,inputs)
        S.need(before==after,"entire same current reader result unchanged before/after")
        previous_pair=dict(prior["pair"]);current_pair=dict(before)
        previous_readers=previous_pair.pop("reader_sources")
        current_readers=current_pair.pop("reader_sources")
        S.need(previous_pair==current_pair,
          "all425 input records,108 artifacts,53 pairs,20 processes and other complete pair fields equal")
        leaves=("pair.py","basis/original-pair.py","pair-edits.json")
        oldbase=PROJECT/"tests/generator_workspace32_abi59_ci_v1"
        S.need(set(previous_readers)=={str(oldbase/name) for name in leaves}
          and set(current_readers)=={str(SOURCE_ROOT/name) for name in leaves},
          "only the three explicitly relocated immutable original reader sources")
        reader_mapping=[]
        for name in leaves:
            oldpath,newpath=oldbase/name,SOURCE_ROOT/name
            oldrow,newrow=previous_readers[str(oldpath)],current_readers[str(newpath)]
            oldraw=inputs.bind(oldpath,oldrow["sha256"]);newraw=inputs.bind(newpath,newrow["sha256"])
            S.need(oldraw==newraw and S.pin(oldraw)==S.pin(newraw)
              and oldrow["bytes"]==newrow["bytes"]==len(oldraw)
              and oldrow["mode"]==newrow["mode"]==420
              and inputs.rows[str(oldpath)]==oldrow and inputs.rows[str(newpath)]==newrow,
              "whole equal reader bytes and modes; each distinct original physical identity retained")
            reader_mapping.append(dict(name=name,original_path=str(oldpath),successor_path=str(newpath),
              original_record=oldrow,successor_record=newrow,complete_bytes_equal=True))
        S.need(R.prior_complete(actual,inputs)==prior
          and modules["stage"].verify_stage(actual.stage,actual.support,actual.capsule,inputs)==source,
          "every old failed record, complete cold product and actual source unchanged")
    return actual,group,dict(suite=S.pin(suite_raw),prior=S.pin(prior_raw),
      native_report=S.pin(native_raw),pure_report=S.pin(pure_raw),
      whole_pair_status=before["status"],complete_inputs=before["total_input_files"],
      complete_artifacts=before["total_artifacts"],original59_cases=59,
      persistent_frames=frames,complete_Owner_endpoints=10,tools=tools,resource_budget=budget,
      complete_actual_h_authority=outer["authority"],
      actual_native_and_pure_pids=pids,original36e_observed_shared_parent_pid=observed_parents[0],
      outer_os_getpid_recorded=False,outer_PID_not_synthesized=True,
      original30s_failed_report=prior["original30s_report"],original30s_failure_preserved=True,
      original_30_second_execution_qualified=False,numerical59_reexecuted_here=False,
      complete_native_evidence_reread=True,exact_three_reader_source_mapping=reader_mapping,
      previous_failed_source_preflight=S.pin(failed_raw),previous_source_failure_reclassified=False)
