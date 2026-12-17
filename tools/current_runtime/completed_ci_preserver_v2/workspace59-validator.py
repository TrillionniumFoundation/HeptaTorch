"""Read complete fixed-CI59 ZIP evidence; never execute native tools or numerical producers."""
import ast
import gzip
import hashlib
import json
from pathlib import PurePosixPath
import struct


def validate_workspace59(plan, archive, lookup):
    """Validate fixed run49978392574 from an already-open zipfile.ZipFile.

    plan is the accompanying fixed-plan.json, or a containing dict with that
    object at plan['workspace59']. lookup maps every complete ZIP filename to
    its ZipInfo. The caller separately verifies the official whole ZIP digest.
    This function reads complete members, captured original modes/identities,
    original source inverses, process streams and raw Owner hashes. It does not
    execute the native tools or rerun the original numerical/Owner semantics.
    """
    def need(ok,message):
        if not ok:raise ValueError("workspace59: "+message)
    need(__debug__,"assertion-enabled caller")
    spec=plan.get("workspace59",plan)
    need(spec["schema"]=="heptatorch.workspace59.fixed-CI49978392574-validation-plan.v1"
         and spec["run_id"]==49978392574 and spec["job_id"]==154058783847
         and spec["head_sha"]=="03c0158c1743c698549fdac0672a92b097f84859"
         and spec["artifact_id"]==17083943606
         and spec["source_sha256"]=="7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
         and spec["native_sha256"]=="631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
         and spec["official_zip"]=={"bytes":2480552551,"sha256":"03ee07179e8c123135a53bf52e0678ddbf67914e6d661bd41d6328f7f7be462f"},"fixed complete official identity")
    all_infos=archive.infolist()
    need(len(all_infos)==len(lookup)==34149 and len({x.filename for x in all_infos})==len(all_infos),"all34149 original uploaded files, no duplicate member")
    for info in all_infos:
        path=PurePosixPath(info.filename)
        need(path.parts and not path.is_absolute() and ".." not in path.parts and str(path)==info.filename
             and "\\" not in info.filename and not info.is_dir()
             and lookup.get(info.filename)==info,"safe complete file lookup")
    checked={};read_bytes=0
    def member(name,wanted=None,collect=False):
        nonlocal read_bytes
        need(name in lookup,"required complete member: "+name)
        info=lookup[name];digest=hashlib.sha256();size=0;data=bytearray() if collect else None
        with archive.open(info,"r") as stream:
            while True:
                block=stream.read(65536)
                if not block:break
                digest.update(block);size+=len(block)
                if data is not None:data.extend(block)
        actual={"bytes":size,"sha256":digest.hexdigest()};read_bytes+=size
        need(size==info.file_size,"complete ZIP member extent and CRC: "+name)
        if wanted is not None:need(actual=={k:wanted[k] for k in ("bytes","sha256")},"entire pinned member: "+name)
        need(checked.setdefault(name,actual)==actual,"member unchanged across complete reads")
        return bytes(data) if collect else actual
    def document(name,wanted=None):
        raw=member(name,wanted,True)
        value=json.loads(raw,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
        need(type(value) is dict,"complete JSON object: "+name)
        return value,checked[name]
    base="_temp/workspace32-original59/";run=base+"run/";arc=base+"archive/"
    workspace="HeptaTorch/HeptaTorch/"
    manifest,manifest_pin=document(arc+"manifest.json",{"bytes":10885933,"sha256":"0cf517229dab66909b2c34a248839a60565f08758c5a1579872c9d8c1e534020"})
    need(manifest["schema"]=="heptatorch.workspace32.original59.complete-CI-physical.v1"
         and manifest["status"]=="CAPTURE_COMPLETE_ORIGINAL_FILES" and manifest["pipeline_status"]=="success"
         and manifest["file_count"]==len(manifest["files"])==17075
         and manifest["payload_bytes"]==sum(r["bytes"] for r in manifest["files"].values())==1514503702
         and manifest["original_absolute_paths_retained"] is True and manifest["original_modes_retained"] is True
         and manifest["source_and_native_reports_reclassified"] is False and manifest["original131_qualified"] is False
         and manifest["historical_full20_source_lineage_replayed"] is False,"complete actual capture scope")
    expected_archive={"bytes":749652748,"sha256":"1c4f9d87cef9307a20dc6b29904212d793d2e070e92377b34f149a6c0e88d553"}
    need(manifest["archive"]==dict(path="complete.tar.xz",**expected_archive),"same full original tar identity")
    member(arc+"complete.tar.xz",expected_archive)
    capture,capture_pin=document(arc+"capture-report.json")
    need(capture["schema"]=="heptatorch.workspace32.original59.complete-CI-capture-result.v1"
         and capture["status"]=="PASS_COMPLETE_PHYSICAL_CAPTURE" and capture["archive"]==expected_archive
         and capture["manifest"]==manifest_pin and capture["file_count"]==17075
         and capture["payload_bytes"]==1514503702 and capture["pipeline_status"]=="success"
         and capture["numerical_qualification_claimed_by_capture"] is False,"complete original capture report")
    expected_restore={"bytes":4043,"sha256":"ffd7436b6524c1c8666e346b676226f40f4883cf0b1b227722f1c84bfb352583"}
    need(capture["restore"]==expected_restore,"whole original restore producer")
    member(arc+"restore.py",expected_restore)
    restored,restore_pin=document(base+"complete-restore-restore-report.json")
    need(restored["schema"]=="heptatorch.workspace32.original59.complete-CI-restore-result.v1"
         and restored["status"]=="PASS_ALL_ORIGINAL_FILES_AND_MODES_RESTORED"
         and restored["files"]==17075 and restored["payload_bytes"]==1514503702
         and restored["manifest"]==manifest_pin and restored["native_executed"] is False
         and restored["Torch_executed"] is False and restored["source_outcomes_reclassified"] is False,"actual complete CI restoration report")
    by_path={}
    for logical,row in manifest["files"].items():
        p=PurePosixPath(logical)
        need(p.parts and not p.is_absolute() and ".." not in p.parts and str(p)==logical,"safe manifest member")
        physical=row["original_physical"]
        need(PurePosixPath(row["original_path"]).is_absolute() and physical["st_size"]==row["bytes"]
             and physical["st_mode"]&0o7777==row["mode"],"complete captured original file identity")
        if row["original_path"] in by_path:
            old=manifest["files"][by_path[row["original_path"]]]
            need(old==row,"every repeated original-path observation agrees completely")
        by_path[row["original_path"]]=logical
    consumed_inputs={};physical_rows=0
    def captured(logical,wanted=None,collect=False):
        need(logical in manifest["files"],"original file selected by complete capture: "+logical)
        row=manifest["files"][logical]
        if wanted is not None:
            need(all(row[k]==wanted[k] for k in ("bytes","sha256")),"complete reported bytes join original capture")
            if "mode" in wanted:need(row["mode"]==wanted["mode"],"original reported mode joins capture")
            if "physical" in wanted:need(row["original_physical"]==wanted["physical"],"every original physical input identity agrees")
        name=base+"complete-restore/"+logical
        if not collect and name in checked:
            need(checked[name]=={k:row[k] for k in ("bytes","sha256")},"whole previously read captured input")
            return checked[name]
        return member(name,row,collect)
    def original_absolute(path,wanted=None,collect=False):
        need(path in by_path,"every actual absolute input must be fully preserved: "+path)
        return captured(by_path[path],wanted,collect)
    def report_inputs(value):
        nonlocal physical_rows
        rows=value.get("inputs",{})
        need(type(rows) is dict and rows,"nonempty original complete input table")
        for name,row in rows.items():
            need(type(name) is str and PurePosixPath(name).is_absolute(),"actual absolute input identity")
            original_absolute(name,row)
            if "physical" in row:physical_rows+=1
            prior=consumed_inputs.setdefault(name,{k:row[k] for k in ("bytes","sha256","mode")})
            need(prior=={k:row[k] for k in ("bytes","sha256","mode")},"same actual input across all original reports")
    reports={};report_pins={}
    for leaf in ("ci-report.json","toolchain/build.json","abi-first/build.json","abi-second/build.json",
                 "pair-before.json","pair-after.json","source-stage/report.json","native59/report.json","pure59/report.json"):
        value,pin=document(run+leaf)
        reports[leaf]=value;report_pins[leaf]=pin
        captured("run/"+leaf,pin)
        report_inputs(value)
    ci=reports["ci-report.json"];source=reports["source-stage/report.json"]
    native=reports["native59/report.json"];pure=reports["pure59/report.json"]
    need(ci["schema"]=="heptatorch.workspace32.original59.independent-ci.v1"
         and ci["status"]=="PASS_FRESH_ORIGINAL_BOOTSTRAP_TWO_WORKSPACE32_COLDS_STRICT_PAIR_AND_ORIGINAL59"
         and str(ci["github_run_id"])=="49978392574" and str(ci["github_run_attempt"])=="1"
         and ci["github_head_sha"]==spec["head_sha"] and ci["error"] is None
         and ci["source_sha256"]==spec["source_sha256"] and ci["native_sha256"]==spec["native_sha256"]
         and ci["original131_qualified"] is False and ci["original35_qualified"] is False
         and ci["historical_full20_source_lineage_replayed"] is False and ci["full_pytorch_rewrite_complete"] is False,
         "complete real CI outcome and explicitly bounded scope")
    for key,value in (("original_bootstrap_phases",12),("original_capacity_controls",16),
       ("ABI_tool_native_processes",20),("complete_ABI_inputs",425),("complete_ABI_artifacts",108),
       ("identical_nonreport_artifact_pairs",53),("original59_cases",59),("actual_tool_and_probe_processes",71),
       ("original_empty_exit2_refusals",10),("persistent_services",2),("persistent_frames",5),("complete_Owner_endpoints",10)):
        need(ci[key]==value,"original CI complete denominator: "+key)
    need(ci["independent_zero_process_original59_replay"] is True
         and ci["native_report"]==report_pins["native59/report.json"]
         and ci["pure_report"]==report_pins["pure59/report.json"]
         and ci["complete_pair_report"]==report_pins["pair-after.json"],"all actual full report pins join")
    boot=reports["toolchain/build.json"]
    need(boot["status"]=="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY" and boot["original_capacity_controls"]==16
         and boot["all_inputs_unchanged"] is True and len(boot["processes"])==12,"original twelve bootstrap phases and sixteen controls")
    before=reports["pair-before.json"];after=reports["pair-after.json"]
    need(before==after and before["status"]=="PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR"
         and before["total_input_files"]==425 and before["total_artifacts"]==108
         and before["identical_nonreport_artifact_pairs"]==53 and before["native_processes"]==20,
         "whole original strict pair unchanged before and after actual59")
    for name,row in before["reader_sources"].items():original_absolute(name,row)
    need(len(before["builds"])==2,"both actual cold products")
    for build in before["builds"]:
        need(len(build["artifacts"])==54,"every original54 product per cold build")
        for name,row in build["artifacts"].items():original_absolute(str(PurePosixPath(build["path"])/name),row)
    sources=spec["fixed_ci_sources"]
    need(len(sources)==28 and sources["tests/generator_workspace32_abi59_ci_v1/source-index.json"]["sha256"]==
         "39ab7d5e73c1fbc3f3373d06f0c13375b827ef802e8e03c262436df10c6ac8b4","all frozen corrected CI producers")
    source_bodies={}
    for name,row in sources.items():
        raw=member(workspace+name,row,True);source_bodies[name]=raw
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["blob"],"complete frozen source Git identity")
        captured("project/"+name,row)
        if name.endswith(".py"):compile(raw,name,"exec",dont_inherit=True,optimize=0)
    index=json.loads(source_bodies["tests/generator_workspace32_abi59_ci_v1/source-index.json"])
    need(index["schema"]=="heptatorch.workspace32.abi59.CI-sources.v1"
         and set(index["files"])==set(sources)-{"tests/generator_workspace32_abi59_ci_v1/source-index.json"},"complete exact27-index plus index source census")
    for name,row in index["files"].items():need(row=={k:sources[name][k] for k in ("bytes","sha256","mode")},"all original source-index pins")
    pair_prefix="tests/generator_workspace32_abi59_ci_v1/"
    original_pair=source_bodies[pair_prefix+"basis/original-pair.py"]
    pair_table=json.loads(source_bodies[pair_prefix+"pair-edits.json"])
    source_pin=lambda raw:{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    need(source_pin(original_pair)==pair_table["original"],"whole frozen original strict pair reader")
    derived_pair=original_pair
    for edit in pair_table["edits"]:
        a,b=edit["before"].encode(),edit["after"].encode()
        need(derived_pair.count(a)==edit["count"] and b not in derived_pair,"entire counted pair forward adaptation")
        derived_pair=derived_pair.replace(a,b)
    need(derived_pair==source_bodies[pair_prefix+"derived-original-pair.py"]
         and source_pin(derived_pair)==pair_table["derived"],"entire exact executed original pair successor")
    pair_inverse=derived_pair
    for edit in reversed(pair_table["edits"]):
        a,b=edit["before"].encode(),edit["after"].encode()
        need(pair_inverse.count(b)==edit["count"],"entire counted pair inverse")
        pair_inverse=pair_inverse.replace(b,a)
    need(pair_inverse==original_pair,"whole complete original strict pair source recovered")
    definitions=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old_defs,new_defs=definitions(original_pair),definitions(derived_pair)
    need(old_defs.keys()==new_defs.keys() and {k for k in old_defs if old_defs[k]!=new_defs[k]}=={"bind_pair"},"all original process and stream helpers unchanged")
    actual_source_paths={n.removeprefix(workspace) for n in lookup if n.startswith(workspace+"tests/generator_workspace32_abi59_ci_v1/")
         or n.startswith(workspace+"tools/current_runtime/generator_abi_workspace32_v2/")}
    need(actual_source_paths==set(sources)-{".github/workflows/hia-workspace32-original59.yml"},"original precise source census, no added source files")
    qualifier=run+"source-stage/qualifier/";parent=run+"source-stage/original740/"
    parent_manifest,parent_pin=document(parent+"package-manifest.json",{"bytes":10978,"sha256":"e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f"})
    need(len(parent_manifest["files"])==62 and {n.removeprefix(parent) for n in lookup if n.startswith(parent)}==set(parent_manifest["files"])|{"package-manifest.json"},"all original63 qualifier files")
    for name,row in parent_manifest["files"].items():member(parent+name,row);captured("run/source-stage/original740/"+name,row)
    names={"admission.py","processes.py","run.py","test_entry.py","observe.py","client.py","probe.hia","controls.py"}
    need(source["schema"]=="heptatorch.workspace32.common2662.abi59.source-stage.v2"
         and source["status"]=="PASS_COMPLETE_ORIGINAL_SOURCE_AND_EXPLICIT_ABI59_SUCCESSOR"
         and source["original_qualifier_files"]==63 and source["derived_files"]==8
         and source["entry59_only"] is True and source["original131_qualified"] is False
         and source["native_executed"] is False and source["Torch_executed"] is False
         and set(source["source_inverse"])==names
         and {n.removeprefix(qualifier) for n in lookup if n.startswith(qualifier)}==names,"all exact eight-source successor artifacts")
    for name,proof in source["source_inverse"].items():
        original=member(parent+name,proof["original"],True)
        derived=member(qualifier+name,proof["derived"],True);reconstructed=original
        for edit in proof.get("changes",[]):
            a,b=edit["before"].encode(),edit["after"].encode();need(reconstructed.count(a)==edit["count"] and b not in reconstructed,"counted entire source forward edit")
            reconstructed=reconstructed.replace(a,b)
        need(reconstructed==derived and proof["whole_original_inverse"] is True,"whole actual executed successor")
        inverse=derived
        for edit in reversed(proof.get("changes",[])):
            a,b=edit["before"].encode(),edit["after"].encode();need(inverse.count(b)==edit["count"],"counted entire source inverse")
            inverse=inverse.replace(b,a)
        need(inverse==original,"complete original source recovered")
        if name.endswith(".py"):
            defs=lambda raw:{n.name:ast.dump(n,include_attributes=False) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
            old,new=defs(original),defs(derived)
            expected={"entry59"} if name=="run.py" else {"ToolAudit"} if name=="processes.py" else set()
            need(old.keys()==new.keys() and {k for k in old if old[k]!=new[k]}==expected,"only original declared function adaptations")
        if name in {"observe.py","client.py","probe.hia","controls.py"}:need(original==derived,"all Owner, wire, probe and dispatcher bytes unchanged")
    need(native["schema"]=="heptatorch.common2662.workspace32.original59.v1"
         and native["status"]=="PASS_ORIGINAL59_ON_EXACT2662_WITH_WORKSPACE32_TOOLS"
         and native["cases"]==59 and native["error"] is None
         and native["source_sha256"]==spec["source_sha256"] and native["native_sha256"]==spec["native_sha256"]
         and native["native_executed"] is True and native["Torch_executed"] is False
         and native["source_stage"]==report_pins["source-stage/report.json"],"actual whole original59 native result")
    need(pure["schema"]=="heptatorch.common2662.workspace32.original59.pure.v1"
         and pure["status"]=="PASS_ALL_ORIGINAL59_ASSERTIONS_AND_COMPLETE_OWNER_RAW_REPLAY"
         and pure["cases"]==59 and pure["error"] is None and pure["native_executed"] is False
         and pure["Torch_executed"] is False and pure["native_report"]==report_pins["native59/report.json"]
         and pure["persistent_frames"]==5 and pure["complete_Owner_endpoints"]==10
         and pure["full_original131_reader_invoked"] is False,"actual complete independent original59 replay result")
    group=native["groups"]["entry59"];subgroup,_=document(run+"native59/entry59/report.json")
    need(subgroup==group and group["status"]=="PASS" and group["cases"]==59
         and group["native_executed"] is True and group["Torch_executed"] is False and group["error"] is None,"whole unmodified original subgroup")
    old_raw=member(run+"native59/entry59/original/report.json",group["original_report"],True)
    replay_raw=member(run+"pure59/original/report.json",pure["replay"]["replayed_report"],True)
    need(old_raw==replay_raw and pure["replay"]["original_report"]==pure["replay"]["replayed_report"]
         and pure["replay"]["tool_calls"]==71 and pure["replay"]["persistent_sessions"]==2
         and pure["replay"]["persistent_frames"]==5 and pure["replay"]["whole_original_expectation_source_unchanged"] is True
         and pure["replay"]["exact_actual_requests_and_responses"] is True,"all original expectations reproduced byte-for-byte in actual pure run")
    old=json.loads(old_raw)
    need(old["status"]=="PASS" and old["case_count"]==len(old["cases"])==59
         and len({r["case"] for r in old["cases"]})==59 and all(r["status"]=="PASS" for r in old["cases"])
         and old["production_image_sha256"]==spec["native_sha256"]
         and old["probe_image_sha256"]==group["actual_current51_probe_sha256"],"all59 complete original actual case rows")
    for name,row in native["native_inventory"].items():captured("run/native59/entry59/"+name,row)
    need(pure["all_complete_native_evidence_files"]==len(native["native_inventory"]),"complete original native file inventory matches replay")
    stages=["git-head-project","git-head-support","git-head-hepta","git-head-capsule","complete-original-source-preflight",
       "original-bootstrap","cold-first","cold-second","complete-pair-before","restore-common207","complete-source-stage",
       "original59-native","independent-original59-pure","complete-pair-after"]
    need([s["name"] for s in ci["stages"]]==stages,"all fourteen original actual stage records")
    for stage in ci["stages"]:
        prefix=run+"processes/"+stage["name"]+"/"
        request,_=document(prefix+"request.json");receipt,_=document(prefix+"runner.json")
        need(request==stage["request"] and receipt==stage["receipt"] and receipt["argv"]==request["argv"],"complete original stage request and receipt")
        need(receipt["started"] is True and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and receipt["exit_code"]==0 and receipt["stderr_bytes"]==0 and not receipt.get("timed_out")
             and not receipt.get("execution_error") and not receipt["forced_cleanup"]
             and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
             and receipt["terminated_process_groups"]==[],"every real original stage completed cleanly")
        for stream in ("stdout","stderr"):member(prefix+"runner."+stream,{"bytes":receipt[stream+"_bytes"],"sha256":receipt[stream+"_sha256"]})
    for label,ref in (("project",spec["head_sha"]),("support","85e80dee5a72ec6d7dfd897b77e09555f8ca73d1"),
        ("hepta","f33d8da316de8fdf27b504371f1a5310997ff548"),("capsule","3e347145592f62692f8beb24a6d097445218a43f")):
        need(member(run+"processes/git-head-"+label+"/runner.stdout",collect=True)==ref.encode()+b"\n","actual fixed Git HEAD stdout")
    tools=group["tool_and_probe_processes"]
    need(len(tools)==71 and [r["index"] for r in tools]==list(range(71)),"all71 actual tool/probe records")
    pids=set()
    for row in tools:
        need(row["started"] is True and type(row["pid"]) is int and row["pid"]>0 and row["pid"] not in pids
             and row["proc_exe_sha256"]==row["binary_sha256"] and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["timed_out"] is False and row["error"] is None
             and not row.get("outer_cleanup_required") and not row.get("cleanup_error"),"actual distinct PID/full-ELF/terminal predicate")
        pids.add(row["pid"])
        path=str(PurePosixPath(row["directory"])/"process.json")
        need(json.loads(original_absolute(path,collect=True))==row,"complete original tool receipt")
        original_absolute(row["argv"][0],{"bytes":manifest["files"][by_path[row["argv"][0]]]["bytes"],"sha256":row["binary_sha256"]})
        for stream in ("input","stdout","stderr"):
            original_absolute(str(PurePosixPath(row["directory"])/(stream+".bin")),{"bytes":row[stream+"_bytes"],"sha256":row[stream+"_sha256"]})
        need(row["stderr_bytes"]==0 and row["exit_code"] in (0,2) and (row["exit_code"]==0 or row["stdout_bytes"]==0),"original success or empty exit2 refusal")
    need(sum(r["exit_code"]==2 for r in tools)==10
         and sum(r["kind"]=="qualification-owned-step-probe" for r in tools)==47
         and sum(r["binary_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f" for r in tools)==11,"all actual original tool denominators")
    links=[r for r in tools if r["current51_object_probe_link"]];reordered=[r for r in tools if r["current51_object_reordered_link"]]
    need(len(links)==len(reordered)==1 and links[0]["binary_sha256"]=="083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"
         and links[0]["input_bytes"]==12967069 and links[0]["input_sha256"]=="9972f53d3252c7b005d284f6b7ce3553c4b7979e182fcf4273cc9dd516d6d8c4"
         and links[0]["exit_code"]==reordered[0]["exit_code"]==0,"same original52-object request and successful complete links")
    children=group["native_children"];need(len(children)==2 and sum(c["frames_completed"] for c in children)==5,"both actual persistent services and five frames")
    frame_count=owner_count=0
    def raw_gzip(name,row):
        nonlocal read_bytes
        digest=hashlib.sha256();count=0
        with archive.open(lookup[name],"r") as encoded:
            with gzip.GzipFile(fileobj=encoded,mode="rb") as stream:
                while True:
                    part=stream.read(65536)
                    if not part:break
                    digest.update(part);count+=len(part)
        read_bytes+=count
        need(count==row["bytes"] and digest.hexdigest()==row["sha256"],"every complete decoded raw Owner/body")
    native_root=run+"native59/entry59/native/"
    for child,image in zip(children,[spec["native_sha256"],group["actual_current51_reordered_image_sha256"]]):
        need(child["started"] is True and child["initialization_error"] is None
             and child["proc_exe_sha256"]==child["expected_image_sha256"]==image,"actual persistent child image")
        saved,_=document(native_root+child["directory"]+"/transport.json");need(saved==child,"complete child transport")
        rq=hashlib.sha256();rs=hashlib.sha256()
        for i,frame in enumerate(child["frames"]):
            need(frame["index"]==i and frame["original_call_returned"] is True and frame["early_stdout_EOF"] is False and frame["error"] is None,"complete ordered actual frame")
            prefix=native_root+frame["directory"]+"/";stored,_=document(prefix+"transport.json");need(stored==frame,"entire frame report")
            request=member(prefix+"request.bin",{"bytes":frame["request_bytes"],"sha256":frame["request_sha256"]},True)
            response=member(prefix+"response.bin",{"bytes":frame["response_bytes"],"sha256":frame["response_sha256"]},True)
            need(member(prefix+"attempted-request.bin",collect=True)==request and request[:8]==b"HTOWNR01" and response[:8]==b"HTOWNS01"
                 and len(request)>=16 and len(response)>=16 and struct.unpack_from("<Q",request,8)[0]==len(request)-16
                 and struct.unpack_from("<Q",response,8)[0]==len(response)-16,"complete actual request and reply wires")
            rq.update(request);rs.update(response)
            for endpoint in ("owner_before","owner_after"):
                row=frame[endpoint];need(row["passed"] is True and row["error"] is None,"actual complete owner observation")
                control=member(native_root+row["control_raw"]["path"],row["control_raw"],True)
                need(len(control)==264 and struct.unpack_from("<2Q",control,32)==(row["pointer"],row["length"])
                     and struct.unpack_from("<Q",control,192)[0]==1 and control[128:192]==bytes(64) and control[256:264]==bytes(8),"complete actual owner-control and cleared entropy bytes")
                raw_gzip(native_root+row["raw"]["path"],row["raw"])
                raw_gzip(native_root+row["decoded"]["path"],row["decoded"])
                need(row["raw"]["bytes"]==row["length"] and bool(row["pointer"])==bool(row["length"]),"entire captured owner extent")
                owner_count+=1
            frame_count+=1
        need(child["frames_completed"]==len(child["frames"]) and rq.hexdigest()==child["request_stream_sha256"]
             and rs.hexdigest()==child["response_stream_sha256"],"complete actual child stream digests")
        need(child["close_calls"]==[{"failed_argument":False,"returned":True,"error":None}]
             and len(child["communications"])==1 and not child.get("outer_cleanup_required"),"one original successful close")
        end=child["communications"][0]
        need(end["stdout_EOF"] is True and end["stderr_EOF"] is True and end["exit_code"]==0
             and end["stdout_bytes"]==end["stderr_bytes"]==0 and end["error"] is None,"actual complete close terminal")
        for stream in ("stdout","stderr"):member(native_root+child["directory"]+"/close-00."+stream,{"bytes":0,"sha256":end[stream+"_sha256"]})
    need(frame_count==5 and owner_count==10,"all five frames and ten full Owner endpoints, no prefix count")
    return dict(status="PASS_COMPLETE_FIXED_CI59_REPORTS_INPUTS_PROCESSES_AND_RAW_ARTIFACT_PINS",run_id=49978392574,
       job_id=154058783847,head_sha=spec["head_sha"],official_artifact_id=17083943606,
       uploaded_files=34149,captured_original_files=17075,captured_original_bytes=1514503702,
       report_pins=report_pins,capture_report_pin=capture_pin,restore_report_pin=restore_pin,manifest_pin=manifest_pin,
       complete_original_archive=expected_archive,whole_corrected_CI_sources=28,original_qualifier_files=63,derived_source_files=8,
       actual_original59_cases=59,actual_tool_processes=71,actual_original_empty_exit2=10,
       actual_persistent_frames=5,complete_raw_Owner_endpoints_hashed=10,complete_unique_report_inputs=len(consumed_inputs),
       reported_physical_input_rows_compared=physical_rows,whole_ZIP_members_read=len(checked),logical_bytes_read=read_bytes,
       actual_CI_native_and_independent_pure_outcomes_verified=True,native_executed_by_validator=False,
       original_numerical_and_Owner_semantics_reexecuted_by_validator=False,Torch_executed=False,
       official_whole_ZIP_digest_must_be_checked_by_caller=True,original131_qualified=False,original35_qualified=False,
       historical_full20_source_lineage_replayed=False,full_pytorch_rewrite_complete=False)
