#!/usr/bin/env python3
"""Receive the whole original failed short32 inputs and one explicitly locked actual two-cold tool artifact."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_BINDING_SHA="2393846c285e840935f55d67b9e63dc04400d85142c118834eec2fbecd48e3da"
_raw=(HERE/"binding.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!=_BINDING_SHA:
    raise AssertionError("whole short32 receiving binding")
_spec=importlib.util.spec_from_file_location("short32_relink_receiving_binding",HERE/"binding.py")
b=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"binding.py"),"exec",dont_inherit=True,optimize=0),b.__dict__)
if (HERE/"binding.py").read_bytes()!=_raw:
    raise AssertionError("whole local binding stable on import")
need,identity=b.need,b.identity


def original_inputs(root, value, helper, receiver, contract, retained, archive_proof):
    requested,scope=receiver.validate_recovery(contract,helper,retained,root,archive_proof)
    prefix="recovered/complete-members/runner-temp/hia-typed-view-coexistence2492/short-callers/short32/"
    cold=root/b.normalized(prefix+"cold")
    source_root=root/b.normalized(prefix+"source")
    actual=b.parse(b.read(cold/"build.json",value["original_failed_build"]))
    manifest_raw=b.read(source_root/"manifest.json",value["original_manifest"])
    manifest=b.parse(manifest_raw)
    need(b.read(cold/"manifest.json")==manifest_raw,
         "the entire original source and cold manifests remain identical")
    wrapper=b.module(ROOT/"tools/current_runtime/typed_view_coexistence_v1/short_portable.py",
        "869db9221d30df09269d19c28b189b3a672441847dd72d95c4f9128d37f8bc4b",
        "short32_current_whole_original_builder")
    implementation,derived,short_proof=wrapper.module(32)
    original,units,summary=implementation.check_sources(manifest,source_root,
        lambda path,expected=None: b.read(path) if expected is None else
            b.read(path,dict(bytes=path.stat().st_size,sha256=expected)))
    need(identity(original)==value["original_short_source"]
         and b.read(cold/"runtime.hepta")==original
         and summary["functions"]==2493 and len(units)==45
         and actual["status"]=="FAIL"
         and actual["short_output_companion_derivation"]==short_proof
         and actual["linker_image16_derivation"]==short_proof["complete_original_image16_derivation"]
         and actual["limits"]==implementation.LIMITS
         and all(actual[key]==item for key,item in summary.items()),
         "complete unchanged original45 source units and failed producer report")
    need(len(actual["processes"])==46 and len(actual["units"])==45
         and actual["processes"][-1]["name"]=="link"
         and actual["processes"][-1]["exit_code"]==2
         and actual["processes"][-1]["stdout_bytes"]==0
         and actual["processes"][-1]["stderr_bytes"]==0,
         "original actual link refusal stays exit2 with complete empty streams")
    inspector=b.module(ROOT/"tools/stack_budget/inspect_stack.py",
        "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92",
        "short32_unchanged_physical_stack_reader")
    request=b.read(cold/"link.request.bin",value["original_request"]["identity"])
    need(request[:8]==b"HIACGS01" and len(request)>=57,
         "entire actual original session-link request")
    count,width,reserved=struct.unpack_from("<3Q",request,8)
    name=request[32:32+width]
    need((count,width,reserved)==(45,25,0) and name==b"coexist60028_short32_step",
         "the original exact25-byte entry and45 actual objects")
    expected=value["original_object_files"]
    need(set(expected)=={entry["name"]+".o" for entry,_,_ in units},
         "all and only45 immutable original object files")
    objects,views,offset=[],[],32+width
    for index,((entry,raw_source,parsed),row,process) in enumerate(zip(units,actual["units"],actual["processes"][:-1])):
        name=entry["name"]
        need(offset+8<=len(request),"complete original object length")
        extent=struct.unpack_from("<Q",request,offset)[0]
        offset+=8
        need(extent==expected[name+".o"]["bytes"] and offset+extent<=len(request),
             "entire original object segment without truncation or padding")
        raw=b.read(cold/(name+".o"),expected[name+".o"])
        need(request[offset:offset+extent]==raw
             and b.read(cold/(name+".hepta"))==raw_source
             and b.read(source_root/entry["path"])==raw_source,
             "every actual original object byte and entire source appear in the original request")
        need(row==dict(name=name,source_sha256=identity(raw_source)["sha256"],
             object_sha256=identity(raw)["sha256"],object_bytes=len(raw),
             functions=parsed["functions"],blocks=parsed["blocks"],instructions=parsed["instructions"],
             compiler_exit=0,compiler_stderr_bytes=0),
             "whole original per-unit compiler result")
        need(process["name"]==name and process["input_bytes"]==len(raw_source)
             and process["input_sha256"]==identity(raw_source)["sha256"]
             and process["stdout_bytes"]==len(raw) and process["stdout_sha256"]==identity(raw)["sha256"]
             and process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
             and process["exit_code"]==0 and process["stderr_bytes"]==0
             and process["stderr_sha256"]==identity(b"")["sha256"]
             and not process.get("timed_out",False)
             and b.read(cold/(name+".stderr"))==b"",
             "all original45 complete successful compiler streams and EOF receipts")
        need(len(raw)<=implementation.LIMITS["object_bytes"] and raw[:6]==b"\x7fELF\x02\x01"
             and struct.unpack_from("<H",raw,16)[0]==1 and struct.unpack_from("<H",raw,18)[0]==62,
             "every original whole relocatable object under unchanged limits")
        if "expected_object_sha256" in entry:
            need(identity(raw)["sha256"]==entry["expected_object_sha256"],
                 "unchanged optional original per-object expectation")
        views.append(inspector.inspect(raw_source,raw))
        objects.append(dict(index=index,name=name,request_offset=offset,
            source=identity(raw_source),object=identity(raw)))
        offset+=extent
    need(offset==len(request) and len(request)<=implementation.LIMITS["link_bytes"],
         "all45 objects consume exact whole original request through EOF")
    stack=inspector.longest(views)
    need(stack["maximum_path_bytes"]<=8384512
         and stack["reserved_helper_and_startup_bytes"]==4096
         and stack["required_stack_bytes"]<=8388608
         and actual["stack"]=={key:item for key,item in stack.items() if key!="per_function_path_bytes"},
         "entire45-object original stack reader and8MiB/4096 reserve; no recompilation")
    need(b.read(cold/"link.stdout")==b.read(cold/"link.stderr")==b"",
         "complete unchanged original failed-link streams")
    runtime=b.read(source_root/"runtime.hepta",value["original_short_source"])
    caller=b.read(ROOT/"tools/current_runtime/typed_view_coexistence_v1/short32.hepta")
    parsed_caller=implementation.parse_source(caller,unit=True)
    addition=parsed_caller["definitions"]["coexist60028_short32_step"]
    need(runtime.endswith(addition) and identity(runtime[:-len(addition)])==value["original_production_source"]
         and b.read(source_root/"coexist_short32.hepta")==caller,
         "removing only the complete diagnostic caller restores the entire fixed2492 aggregate")
    return dict(complete_original_recovery_scope=scope,complete_original_request=identity(request),
        complete_original_objects=objects,complete_stack=stack,
        original_failed_report=identity(b.read(cold/"build.json")),original_manifest=identity(manifest_raw),
        original_source=identity(runtime),complete_source_summary=summary,
        original_expected_native_sha256=manifest.get("expected_native_sha256"),
        complete_original_short_wrapper_derivation=short_proof,
        original_failed_run_remains="failure",original_objects_recompiled=False,
        entire_request_byte_preserved=True,requested_diagnostic_files=requested)


def discovery_official(value, lock, helper, token, output):
    wanted=value["dedicated_discovery"]
    api=dict(repository=value["repository"])
    attempt="/actions/runs/"+str(wanted["run_id"])+"/attempts/"+str(wanted["attempt"])
    run=helper.api_json(api,attempt,token,output/"official-run.json")
    jobs=helper.api_json(api,attempt+"/jobs?per_page=100&page=1",token,output/"official-jobs.json")
    artifact=helper.api_json(api,"/actions/artifacts/"+str(lock["artifact_id"]),token,output/"official-artifact.json")
    need(run["id"]==wanted["run_id"] and run["run_attempt"]==wanted["attempt"]
         and run["head_sha"]==wanted["head"] and run["path"]==wanted["workflow_path"]
         and run["status"]=="completed" and run["conclusion"]=="success",
         "exact successful actual dedicated double-cold run")
    need(jobs["total_count"]==len(jobs["jobs"])==1,"entire dedicated discovery job census")
    job,=jobs["jobs"]
    need(job["id"]==lock["job_id"]==wanted["job_id"] and job["name"]==wanted["job_name"]
         and job["run_id"]==wanted["run_id"]
         and job["run_attempt"]==wanted["attempt"] and job["head_sha"]==wanted["head"]
         and job["status"]=="completed" and job["conclusion"]=="success",
         "exact complete successful dedicated discovery job")
    workflow=b.parse(b.read(ROOT/b.normalized(wanted["workflow_path"]),
        value["fixed_inputs"][wanted["workflow_path"]]))
    need(set(workflow["jobs"])=={wanted["job_name"]},"one whole declared original discovery job")
    declared=workflow["jobs"][wanted["job_name"]]["steps"]
    need(len(declared)==14,"all fourteen original source/bootstrap/build/export/archive/upload stages")
    names=["Set up job",*[row["name"] for row in declared],
           "Post "+declared[1]["name"],"Post "+declared[0]["name"],"Complete job"]
    steps=job["steps"]
    need(type(steps) is list and [row["name"] for row in steps]==names
         and all(type(row["number"]) is int and row["number"]>0 for row in steps)
         and all(left["number"]<right["number"] for left,right in zip(steps,steps[1:]))
         and all(row["status"]=="completed" for row in steps),
         "entire original actual step order, including setup/posts; original numbering may have gaps")
    primary,retry=steps[12],steps[13]
    need(declared[11]["id"]=="evidence" and declared[12]["id"]=="evidence-retry",
         "actual original upload/retry positions")
    base="hia-linker-short-entry-discovery-"+str(wanted["run_id"])+"-"+str(wanted["attempt"])
    if primary["conclusion"]=="success":
        need(retry["conclusion"]=="skipped","original retry is skipped after primary success")
        selected_name=base
        selected_step=primary
    else:
        need(primary["conclusion"]=="failure" and retry["conclusion"]=="success",
             "exact original complete-artifact retry path")
        selected_name=base+"-retry"
        selected_step=retry
    need(all(row["conclusion"]=="success" for i,row in enumerate(steps) if i not in (12,13))
         and lock["artifact_name"]==selected_name,
         "all original non-upload steps succeed and complete artifact name follows the actual successful branch")
    need(artifact["id"]==lock["artifact_id"] and artifact["name"]==lock["artifact_name"]
         and artifact["size_in_bytes"]==lock["zip"]["bytes"]
         and artifact["digest"]=="sha256:"+lock["zip"]["sha256"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"]==wanted["run_id"]
         and artifact["workflow_run"]["head_sha"]==wanted["head"],
         "exact full authentic dedicated discovery artifact")
    return dict(run=run,jobs=jobs,artifact=artifact,complete_original_step_names=names,
        selected_complete_upload_step=selected_step,selected_artifact_name=selected_name)


def discovery_inputs(root, value, lock, proof):
    prefix="runner-temp/hia-linker-short-entry-discovery/"
    base=root/"complete-members"/b.normalized(prefix[:-1])
    manifest=b.parse(b.read(root/"original-manifest.json"))
    members={row["path"]:row for row in manifest["members"]}
    need(set(proof["complete_selected_members"])=={
         name for name,row in members.items() if row["kind"]=="file" and
         (name.startswith(prefix) or name in lock["source_pins"] or name in lock["required_members"])},
         "complete discovery subtree and all actual fixed sources, without omission")
    def raw(name,expected=None):
        member=prefix+str(b.normalized(name))
        need(member in proof["complete_selected_members"],"complete actual discovery file")
        wanted=proof["complete_selected_members"][member]
        need(expected is None or expected==wanted,"complete pinned actual discovery identity")
        return b.read(base/b.normalized(name),wanted)
    reports={name:b.parse(raw(name,pin)) for name,pin in lock["complete_report_identities"].items()}
    complete=reports["evidence/discovery.json"]
    need(complete["schema"]=="heptatorch.linker-short-entry.double-cold-discovery.v1"
         and complete["status"]=="PASS_TWO_COMPLETE_SHORT_ENTRY_DISCOVERY_BUILDS_ONLY"
         and complete["complete_native_candidate"]==lock["candidate_native"]
         and complete["every_native_byte_equal"] is True
         and complete["complete_native_discovery_processes"]==8
         and complete["complete_native_discovery_builds"]==2
         and complete["entire_native_outputs_and_all_process_streams_read"] is True
         and complete["native_executed_by_reader"] is complete["Torch_executed"] is False
         and complete["application_qualified"] is complete["native_identity_locked"] is False
         and complete["production_linker_replaced"] is False
         and complete["original_application_or_Owner_tests_executed"] is False,
         "the entire locked discovery report retains build-only scope")
    original_root=PurePosixPath(complete["root"])
    roots=manifest["source_roots"]
    need(str(original_root)==str(PurePosixPath(roots["runner-temp"])/"hia-linker-short-entry-discovery"),
         "original actual producer root is bound to its complete archive")
    need(complete["complete_fixed_source_admission"]==reports["evidence/fixed-source-admission.json"]
         and complete["complete_source_preflight"]==reports["source-check/source-check.json"]
         and complete["complete_actual_Node_guard_controls"]==reports["evidence/guard-controls.json"]
         and complete["complete_original_toolchain"]==reports["toolchain/build.json"],
         "all complete embedded original source,Node,bootstrap reports equal the actual full files")
    source=reports["source-check/source-check.json"]
    need(source["status"]=="PASS_COMPLETE_SHORT_ENTRY_SOURCE_DERIVATION_ONLY"
         and source["complete_source"]==b.DISCOVERY_SOURCE
         and raw("source-check/linker.hepta",b.DISCOVERY_SOURCE),
         "complete fixed dedicated HIA admitted by the actual source gate")
    fixed=reports["evidence/fixed-source-admission.json"]
    wanted={name.removeprefix("workspace/"):fact for name,fact in lock["source_pins"].items()}
    need(all(name.startswith("workspace/") for name in lock["source_pins"])
         and fixed["complete_literal_pins"]==len(wanted)==118
         and set(fixed["complete_inputs"])==set(wanted),
         "all118 actual original fixed discovery inputs")
    for name,fact in wanted.items():
        row=fixed["complete_inputs"][name]
        need(row["identity"]==fact and row["snapshot"]=="evidence/fixed-sources/"+name
             and raw(row["snapshot"],fact)==b.read(root/"complete-members/workspace"/b.normalized(name),fact)
             and int(members[prefix+row["snapshot"]]["mode"],8)==0o400,
             "every complete original source and readonly prebuild snapshot")
    snapshots=complete["complete_readonly_input_snapshots"]
    need(type(snapshots) is dict and snapshots,"complete original dynamic physical input bindings")
    snapshot_names=set()
    for name,row in snapshots.items():
        absolute=PurePosixPath(name)
        need(type(name) is str and absolute.is_absolute() and str(absolute)==name and ".." not in absolute.parts
             and type(row) is dict and set(row)=={"identity","physical","mode","snapshot"}
             and set(row["physical"])==set(b.FIELDS)
             and all(type(item) is str and item.isdecimal() for item in row["physical"].values())
             and type(row["mode"]) is int and row["mode"]==stat.S_IMODE(int(row["physical"]["st_mode"]))
             and stat.S_ISREG(int(row["physical"]["st_mode"]))
             and int(row["physical"]["st_size"])==row["identity"]["bytes"],
             "whole original seven-field physical receipt and original permission mode")
        relative="discovery-input-snapshots/"+row["identity"]["sha256"]+".bin"
        need(row["snapshot"]==relative,"one canonical hash-named whole input snapshot")
        observed=raw(relative,row["identity"])
        need(int(members[prefix+relative]["mode"],8)==0o400,
             "stored snapshot0400 is distinct from original input permission mode")
        snapshot_names.add(relative)
        matches=[]
        for label,directory in roots.items():
            parent=PurePosixPath(directory)
            if absolute.is_relative_to(parent) and absolute!=parent:
                matches.append(label+"/"+absolute.relative_to(parent).as_posix())
        need(len(matches)<=1,"one original archive root per original input")
        if matches:
            member,=matches
            need(member in members and members[member]["kind"]=="file"
                 and int(members[member]["mode"],8)==row["mode"]
                 and dict(bytes=members[member]["size"],sha256=members[member]["sha256"])==row["identity"],
                 "whole root-relative original bytes/mode also match the readonly snapshot")
            if member in proof["complete_selected_members"]:
                need(b.read(root/"complete-members"/b.normalized(member),row["identity"])==observed,
                     "entire separately retained original input equals its readonly snapshot")
    need({name[len(prefix):] for name,row in members.items()
          if row["kind"]=="file" and name.startswith(prefix+"discovery-input-snapshots/")}==snapshot_names,
         "all original readonly snapshots are checked; no external path is opened on this receiver")
    products=[]
    for side in ("a","b"):
        item=complete["complete_discovery_"+side]
        report=reports[side+"/build.json"]
        need(item["report"]==report and item["source_admission"]==reports[side+"/source-admission.json"]
             and item["bootstrap_derivation"]==reports[side+"/build-derivation.json"]
             and item["product"]==lock["candidate_native"]
             and item["product_path"]==str(original_root/side/"generator-session-linker-short-entry")
             and report["status"]=="PASS_UNPINNED_SHORT_ENTRY_DISCOVERY_BUILD"
             and report["native_identity_locked"] is False and report["native_lock"] is None
             and report["candidate_executed"] is report["application_executed"] is False
             and report["entropy_source_sha256"]==b.DISCOVERY_SOURCE["sha256"]
             and report["build_derivation"]==item["bootstrap_derivation"]==source["complete_bootstrap_derivation"]
             and item["source_admission"]==source["complete_source_derivation"],
             "all complete original per-cold source/build dictionaries match independently locked reports")
        products.append(raw(side+"/generator-session-linker-short-entry",lock["candidate_native"]))
        need(int(members[prefix+side+"/generator-session-linker-short-entry"]["mode"],8)==0o700,
             "entire actual dedicated tool has its original executable mode")
        need(raw(side+"/linker.hepta",b.DISCOVERY_SOURCE)==raw("source-check/linker.hepta",b.DISCOVERY_SOURCE),
             "whole current dedicated HIA bytes")
        need([row["name"] for row in report["processes"]]==
             ["compile-bootstrap","link-bootstrap","compile-entropy","link-entropy"],
             "all four original tool processes")
        for process in report["processes"]:
            label=process["name"]
            need(process["started"] is process["stdout_EOF"] is process["stderr_EOF"] is True
                 and process["timed_out"] is False and process["exit_code"]==0,
                 "all original process success and complete stream EOFs")
            for stream,key in (("input","stdin"),("stdout","stdout"),("stderr","stderr")):
                data=raw(side+"/"+label+"/"+stream+".bin",
                    dict(bytes=process[key+"_bytes"],sha256=process[key+"_sha256"]))
                if stream=="stderr":
                    need(data==b"","no suppressed original native-tool stderr")
            tool_path=process["argv"][0]
            need(process["argv"]==[tool_path] and tool_path in snapshots
                 and snapshots[tool_path]["identity"]["sha256"]==process["tool_sha256"],
                 "entire actual native tool named by every original process receipt")
        need(raw(side+"/link-entropy/stdout.bin",lock["candidate_native"])==products[-1],
             "whole original final linker stdout is the actual saved tool ELF")
    need(products[0]==products[1] and products[0][:6]==b"\x7fELF\x02\x01"
         and struct.unpack_from("<H",products[0],16)[0]==2
         and struct.unpack_from("<H",products[0],18)[0]==62,
         "both complete native discovery ELF bytes are identical x86-64 executables")
    return dict(complete_discovery_report=complete,complete_report_identities=lock["complete_report_identities"],
        complete_actual_candidate=lock["candidate_native"],
        original_physical_receipts_retained=True,complete_readonly_snapshots_checked=len(snapshots),
        current_host_stat_equated_to_original_host=False,all_original_streams_retained=True,
        build_only_evidence_not_runtime_qualification=True),products[0]


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--preflight",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal isolated Python with complete assertions")
    value=b.contract()
    lock=b.enabled(value)
    preflight=b.preflight(args.preflight.resolve(strict=True))
    output=args.output.absolute()
    need(not output.exists(),"fresh complete original/tool receiving root")
    output.mkdir(parents=True,exist_ok=False)
    for name in ("original","discovery"):
        (output/name).mkdir()
    report=dict(schema="heptatorch.explicit2492.short32-relink-received.v1",status="RUNNING",
        original_failed_run_remains="failure",archived_code_executed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        runtime_qualified=False,public_qualification="HOLD")
    token=os.environ.pop("GITHUB_TOKEN")
    try:
        receiver=b.module(ROOT/value["original_receiver"]["path"],value["original_receiver"]["sha256"],
            "short32_unchanged_complete_original_recovery_receiver")
        original_contract,helper,retained=receiver.sources(output/"original")
        need(original_contract==value["complete_original_receiving_contract"],
             "whole exact original successful recovery contract")
        report["original_official"]=receiver.official(original_contract,helper,token,output/"original")
        original_zip=output/"original-recovery.zip"
        report["original_zip"]=helper.download(original_contract,token,original_zip)
        archive=receiver.archive(original_zip,original_contract,output/"original")
        need(dict(member_count=archive["member_count"],uncompressed_bytes=archive["complete_uncompressed_bytes"])
             ==original_contract["source_archive_directory"],"complete original243-member recovery ZIP")
        b.save(output/"original/complete-ZIP-readback.json",archive)
        original=original_inputs(output/"original",value,helper,receiver,original_contract,retained,archive)
        report.update(original)
        report["original_reader_sources"]=receiver.source_recheck(retained,output/"original")
        report["discovery_official"]=discovery_official(value,lock,helper,token,output/"discovery")
        archive_contract=dict(repository=value["repository"],**lock)
        tool_zip=output/"dedicated-discovery.zip"
        report["discovery_zip"]=helper.download(archive_contract,token,tool_zip)
        proof=helper.complete_archive(tool_zip,archive_contract,output/"discovery")
        b.save(output/"discovery/complete-archive-readback.json",proof)
        receipt,tool=discovery_inputs(output/"discovery",value,lock,proof)
        report["complete_dedicated_discovery"]=receipt
        target=output/"dedicated-linker"
        with target.open("xb") as stream:
            need(stream.write(tool)==len(tool),"complete immutable dedicated linker copy")
        target.chmod(0o500)
        need(b.read(target,lock["candidate_native"])==tool,"whole locked dedicated linker copy")
        need(b.source_inventory()==preflight["sources"],"current source closure unchanged by receiving")
        report.update(status="PASS_COMPLETE_ORIGINAL_SHORT32_AND_LOCKED_DEDICATED_TOOL_RECEIPTS",
            original_request=value["original_request"]["identity"],
            sources=preflight["sources"],preflight=identity(b.read(args.preflight)),
            both_entire_actual_tool_ELFs_compared=True,all45_original_objects_byte_checked=True)
    except BaseException:
        report["status"]="FAIL_COMPLETE_SHORT32_RELINK_RECEIVING"
        report["traceback"]=traceback.format_exc()
        raise
    finally:
        del token
        b.save(output/"report.json",report)
    print(json.dumps(dict(status=report["status"],original_request=report["original_request"],
        original_objects=len(report["complete_original_objects"]),native_executed=False,
        original_failed_run_remains="failure",public_qualification="HOLD"),sort_keys=True),flush=True)


if __name__=="__main__":
    main()
