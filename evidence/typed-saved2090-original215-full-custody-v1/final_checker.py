#!/usr/bin/env python3
"""Read only original Saved2090 CI evidence; no compiler/candidate/Oracle execution."""
import argparse, ast, copy, hashlib, importlib.util, json, os, re, stat, sys, types
from pathlib import Path

ZIP_PIN=dict(bytes=37346536,sha256="a9d5f8e0a2e5fd4b64e78cdad35dce78d9d1d21b96ffb98dba004fb70b4ba201")
SOURCE_PIN=dict(bytes=6586178,sha256="aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df",git_blob_sha1="f2cd1aca73386a500e13656e6d0cb3c2eb06046a")
ELF_PIN=dict(bytes=8056832,sha256="f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962")
RUN=49495352864;JOB=152371867458;HEAD="bc9f4cea3cd5797ec0b2ec118b7c7ef0fe336e12"
PREFIX="runner-temp/typed-saved2090-source-cold-ci"
READER="workspace/tools/ci/typed_saved2090_cold_v1/artifacts38.py"
ORIGINAL="workspace/tests/native_extensions_v3/cold_pair.py"

def need(v,m):
    if not v:raise AssertionError(m)
def sig(s):
    return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def whole(p):
    p=Path(p); before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"complete ordinary independent file "+str(p))
    with p.open("rb")as f:
        need(sig(os.fstat(f.fileno()))==sig(before),"same opened file")
        b=f.read();need(f.read(1)==b"" and sig(os.fstat(f.fileno()))==sig(before),"whole read EOF")
    need(sig(p.lstat())==sig(before) and len(b)==before.st_size,"stable full file")
    return b,dict(path=str(p),**pin(b),mode=stat.S_IMODE(before.st_mode),physical=sig(before))
def parse(raw):
    return json.loads(raw)
def save(p,value):
    data=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with Path(p).open("xb")as f:f.write(data)
    return pin(data)
def content(sdk):
    c=sdk.get("structuredContent",{})
    if isinstance(c.get("content"),str):return json.loads(c["content"])
    return c

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--directory",type=Path,required=True);a=ap.parse_args()
    D=a.directory.resolve(strict=True);scan=D/"full-scan"
    zip_raw,zip_actual=whole(D/"artifact.zip")
    need({k:zip_actual[k]for k in ZIP_PIN}==ZIP_PIN,"original complete ZIP");del zip_raw
    scanned=parse(whole(scan/"result.json")[0]);manifest=parse(whole(scan/"manifest.json")[0])
    need(scanned["status"]=="PASS_COMPLETE_ORIGINAL_ZIP_TAR_AND_SELECTED_BODIES"
         and scanned["zip"]==ZIP_PIN and scanned["scan"]["members"]==580
         and scanned["scan"]["selected_unique_bodies"]==513
         and scanned["scan"]["selected_bytes"]==179480007
         and scanned["scan"]["tar_bytes"]==180469760
         and scanned["scan"]["tar_sha256"]=="ca3eea4586ea8a673b2cebe6ae8af630d2a673139613752182be62123ed52109",
         "full raw PAX/ZIP scanner actual")
    need(manifest["missing_inputs"]==[],"no omitted requested evidence")
    declared={x["path"]:x for x in manifest["members"]}
    need(len(declared)==580,"entire unique original member population")
    selection={x["path"]:x for x in scanned["scan"]["selection"]}
    need(set(selection)=={n for n,r in declared.items()if r["kind"]=="file"},"all513 regular bodies")
    files={};local_records={}
    for n,row in selection.items():
        need(row["original_record"]==declared[n],"exact selected original manifest record "+n)
        p=scan/row["body_file"];b,r=whole(p)
        need(len(b)==declared[n]["size"] and r["sha256"]==declared[n]["sha256"],"whole transported body "+n)
        files[n]=p;local_records[n]=r
    def data(n):return whole(files[n])[0]
    def js(n):return parse(data(n))
    roots=manifest["source_roots"]
    need(roots=={"workspace":"/home/runner/work/HeptaTorch/HeptaTorch","runner-temp":"/home/runner/work/_temp"},"exact original archive source roots")
    def archived(path):
        hits=[]
        for role,base in roots.items():
            if path.startswith(base+"/"):hits.append(role+path[len(base):])
        need(len(hits)==1 and hits[0]in files,"complete original absolute input exists "+path)
        return hits[0]
    pair=js(PREFIX+"/pair.json")
    need(pair["schema"]=="heptatorch.typed-saved2090.formal-source-and-cold-pair.v1"
         and pair["status"]=="PASS_FORMAL_SOURCE_AND_TWO_COMPLETE_COLD_BUILDS_ONLY"
         and pair["source"]==SOURCE_PIN and pair["native"]==ELF_PIN
         and pair["functions"]==2090 and pair["blocks"]==22845 and pair["instructions"]==90104
         and pair["unchanged_functions"]==2075 and pair["units_per_build"]==38
         and pair["compile_link_processes"]==78 and pair["equal_complete_artifacts"]==120
         and pair["candidate_executed"]is False and pair["Torch_executed"]is False
         and pair["runtime_qualified"]is False and pair["toolchain_bootstrapped"]is False,
         "entire original formal-source/two-cold qualification boundary")
    historical={}; record_count=0
    def bind_record(record):
        nonlocal record_count
        path=record["path"];name=archived(path);raw=data(name);m=declared[name];p=pin(raw)
        need(all(record[k]==p[k]for k in p),"all whole original three-field file pins "+path)
        need(record["mode"]==int(m["mode"],8)
             and len(record["physical"])==7 and record["physical"][2]==len(raw)
             and stat.S_ISREG(record["physical"][3])
             and stat.S_IMODE(record["physical"][3])==record["mode"]
             and record["physical"][4]==m["mtime_ns"] and record["physical"][6]==1,
             "original byte/mode/mtime/nlink record against independent archive "+path)
        if path in historical:need(historical[path]==record,"same original captured inode/ns record "+path)
        historical[path]=record;record_count+=1
        return raw
    need(len(pair["complete_rechecked_records"])==428,"complete428 pair input records")
    for path,row in pair["complete_rechecked_records"].items():
        need(path==row["path"],"record key equals original path");bind_record(row)
    bind_record(pair["formal_source_report"])
    for row in pair["original_reports"]:bind_record(row)
    need(len(pair["actual_native_artifact_records"])==2,"both original actual physical sets")
    for table in pair["actual_native_artifact_records"]:
        need(len(table)==120,"each whole120 physical original inventory")
        for row in table.values():bind_record(row)
    for key in pair["actual_native_artifact_records"][0]:
        l=pair["actual_native_artifact_records"][0][key];r=pair["actual_native_artifact_records"][1][key]
        need(l["physical"][:2]!=r["physical"][:2],"original builds had independent artifact inodes "+key)
        need(bind_record(l)==bind_record(r),"complete original artifact pair bytes "+key)
    source=js(PREFIX+"/source/report.json")
    reports=[js(PREFIX+"/"+s+"/report.json")for s in ("first","second")]
    need(source["status"]=="PASS_FORMAL_SOURCE_ONLY" and source["source"]==SOURCE_PIN
         and source["functions"]==2090 and source["blocks"]==22845 and source["instructions"]==90104
         and source["units"]==38 and source["core_units"]==36
         and source["formal_original_python_parser_executed"]is True
         and source["formal_original_python_partition_executed"]is True
         and source["predicted_units_fully_matched"]is True
         and source["all_inputs_and_generated_sources_rechecked"]is True
         and all(source[k]is False for k in ("compiler_executed","linker_executed","result_executable_executed","Torch_executed","runtime_qualified","historical_qualification_transferred")),
         "whole original SOURCE result and exclusion boundary")
    need(len(source["bound_input_inventory"])==25 and len(source["generated_input_inventory"])==44
         and len(source["complete_output_inventory"])==47,"all25/44/47 SOURCE fields")
    expected_source={n[len(PREFIX+"/source/"):]for n in files if n.startswith(PREFIX+"/source/")}
    need(expected_source==set(source["complete_output_inventory"])|{"report.json"},"whole SOURCE output population48")
    for tab in (source["bound_input_inventory"],source["generated_input_inventory"],source["complete_output_inventory"]):
        for row in tab.values():bind_record(row)
    stages=[]
    def stage(s):
        need(s["actual"]["original"]["argv"]==s["command"]
             and s["actual"]["original"]["timeout_seconds"]==s["timeout_seconds"],"whole original supervised argv/limit")
        actual=s["actual"]
        rr=parse(bind_record(actual["receipt"]))
        need(rr==actual["original"] and rr["started"]is True and rr["exit_code"]==0
             and rr["stdout_EOF"]is True and rr["stderr_EOF"]is True
             and not rr.get("timed_out") and not rr.get("forced_cleanup")
             and not rr.get("execution_error") and not rr.get("cleanup_errors")
             and not rr.get("running_descendants_after_cleanup"),"actual original stage terminal and EOF")
        for kind in ("stdout","stderr"):
            raw=bind_record(actual["streams"][kind])
            need(len(raw)==rr[kind+"_bytes"] and hashlib.sha256(raw).hexdigest()==rr[kind+"_sha256"],"whole original stage stream "+kind)
        stages.append(dict(label=s["label"],command=s["command"],timeout_seconds=s["timeout_seconds"],receipt=pin(bind_record(actual["receipt"]))))
    for st in source["stages"]:stage(st)
    for side,r in zip(("first","second"),reports):
        need(r["status"]=="PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY"
             and r["functions"]==2090 and r["blocks"]==22845 and r["instructions"]==90104
             and r["units"]==38 and r["compile_link_processes"]==39 and r["supervised_python_stages"]==2
             and r["actual_native"]==pair["actual_native_artifact_records"][("first","second").index(side)]["heptatorch"]
             and {k:r["actual_native"][k]for k in ("bytes","sha256")}==ELF_PIN
             and r["all_original120_artifacts_bound"]is True
             and r["all_complete_inputs_rechecked"]is True and r["source_sha256"]==SOURCE_PIN["sha256"]
             and all(r[k]is False for k in ("result_executable_executed","Tensor_executed","Torch_executed","runtime_qualified","historical_numeric_qualification_transferred","automatic_retry")),
             "each actual untouched cold result")
        need(len(r["bound_input_inventory"])==66 and len(r["generated_input_inventory"])==7,"each66+7 original cold inputs")
        for tab in (r["bound_input_inventory"],r["generated_input_inventory"]):
            for row in tab.values():bind_record(row)
        for st in r["stages"]:stage(st)
        need(data(PREFIX+"/"+side+"/source-policy.json")==data(PREFIX+"/source/source-policy.json"),"whole common SOURCE policy")
        need(data(PREFIX+"/"+side+"/source.hepta")==data(PREFIX+"/source/source.hepta"),"whole common source")
        need(data(PREFIX+"/"+side+"/partition/manifest.json")==data(PREFIX+"/source/partition/manifest.json"),"whole partition manifest")
        for n in ("rng03",*[f"typed_saved2090_v1_{i:02d}"for i in range(36)],"owners"):
            need(data(PREFIX+"/"+side+"/partition/units/"+n+".hepta")==data(PREFIX+"/source/partition/units/"+n+".hepta"),"all38 complete generated unit bytes")
    need(len(stages)==5,"one formal and four cold supervised Python stages")

    api=parse(whole(D/"original-api.json")[0]);log_raw=whole(D/"original-job.log")[0]
    need(api["run_id"]==RUN and api["job_id"]==JOB and api["head"]==HEAD,"original API identities")
    last=content(api["original_run_observations"][-1])
    run=last["workflow_runs"][0]if "workflow_runs"in last else last
    need(run["id"]==RUN and run["head_sha"]==HEAD and run["event"]=="push" and run["run_attempt"]==1
         and run["path"]==".github/workflows/typed-saved2090-source-cold.yml"
         and run["status"]=="completed" and run["conclusion"]=="success","original terminal run")
    jobs=api["jobs"]["structuredContent"]["jobs"]
    need(len(jobs)==1 and jobs[0]["id"]==JOB and jobs[0]["run_id"]==RUN
         and set(jobs[0])=={"id","name","status","conclusion","run_id","logs_url","steps"}
         and jobs[0]["name"]=="source-and-two-cold-builds"
         and jobs[0]["status"]=="completed" and jobs[0]["conclusion"]=="success","original complete job bound through original run_id to exact run head")
    steps={s["number"]:s for s in jobs[0]["steps"]}
    for n in (4,5,6,7,8,9,10,12):need(steps[n]["conclusion"]=="success","actual original successful step"+str(n))
    need(steps[11]["conclusion"]=="skipped","original upload retry not used")
    arts=api["artifacts"]["structuredContent"]["artifacts"]
    need(len(arts)==1 and arts[0]["id"]==16858814768 and arts[0]["size_in_bytes"]==ZIP_PIN["bytes"]
         and arts[0]["digest"]=="sha256:"+ZIP_PIN["sha256"]
         and arts[0]["name"]=="typed-saved2090-source-cold-49495352864-1"
         and arts[0]["workflow_run"]["id"]==RUN and arts[0]["workflow_run"]["head_sha"]==HEAD,
         "entire original artifact metadata")
    rows=[]
    for line in log_raw.decode("utf-8-sig").splitlines():
        m=re.match(r"^\d{4}-\d\d-\d\dT[0-9:.]+Z (\{.*\})$",line)
        if m:
            try:rows.append(json.loads(m[1]))
            except json.JSONDecodeError:pass
    emitted=[r for r in rows if r.get("schema")==pair["schema"]]
    need(len(emitted)==1 and emitted[0]=={k:v for k,v in pair.items()if k not in ("complete_rechecked_records","actual_native_artifact_records")},
         "whole original stdout pair equals full physical pair projection")
    srcrows=[r for r in rows if r.get("status")=="PASS_FORMAL_SOURCE_ONLY"]
    coldrows=[r for r in rows if r.get("status")=="PASS_PINNED_TOOLCHAIN_COLD_DISCOVERY_ONLY"]
    need(len(srcrows)==1 and len(coldrows)==2,"all original SOURCE and two cold stdout summaries")
    for row in coldrows:need(row["native_bytes"]==ELF_PIN["bytes"]and row["native_sha256"]==ELF_PIN["sha256"]and row["units"]==38 and row["result_executable_executed"]is False,"exact original cold stdout")
    for key,value in srcrows[0].items():need(source[key]==value,"whole original SOURCE stdout field "+key)

    replay=D/"unchanged-reader-replay";replay.mkdir(mode=0o700)
    selected=[ORIGINAL,READER]+[n for n in files if any(n.startswith(PREFIX+"/"+s+"/native/")for s in ("first","second"))]
    need(len(selected)==246,"two122-file native roots plus exact two original readers")
    created={}
    for name in selected:
        target=replay/name;target.parent.mkdir(parents=True,exist_ok=True)
        raw=data(name)
        with target.open("xb")as f:f.write(raw)
        os.chmod(target,int(declared[name]["mode"],8))
        copied,record=whole(target);need(copied==raw,"complete independent replay materialization")
        created[name]=record
    helper_raw=data(READER)
    need(pin(helper_raw)==dict(bytes=4029,sha256="48596383ea10e192f187a65a20cbba2e79ea00d061885e578f72ea13d8c2a1f8",git_blob_sha1="bb5f78f1bcdc64c4a5b22a32fb9764de82e8e899"),"original38 reader whole")
    mod=types.ModuleType("original_saved2090_artifact_reader");mod.__file__=str(replay/READER)
    exec(compile(helper_raw,mod.__file__,"exec",dont_inherit=True,optimize=0),mod.__dict__)
    a_native=replay/PREFIX/"first/native";b_native=replay/PREFIX/"second/native"
    proof=mod.proof(replay/"workspace")
    need(proof==pair["original_reader_inverse"],"original38 derivation and all unchanged36-reader functions")
    actual=mod.check(a_native,b_native,2090,"typed_saved2090_v1",replay/"workspace")
    expected=copy.deepcopy(pair["original_complete_pair_result"])
    expected["first"]["directory"]=str(a_native);expected["second"]["directory"]=str(b_native)
    need(actual==expected,"whole original120/78 reader result, only two independent physical root paths")
    for name,record in created.items():need(whole(replay/name)[1]==record,"all local replay inputs unchanged")
    result=dict(schema="heptatorch.saved2090-formal215.full-original-custody-replay.v1",
        status="PASS_ORIGINAL_ARCHIVE_AND_UNCHANGED120_ARTIFACT_READER",
        run_id=RUN,job_id=JOB,head_sha=HEAD,source=SOURCE_PIN,actual_ELF=ELF_PIN,
        source_functions=2090,blocks=22845,instructions=90104,units_per_build=38,compile_link_processes=78,
        original_zip=ZIP_PIN,original_tar=scanned["scan"]["tar_sha256"],tar_bytes=180469760,
        entire_archive_members=580,regular_body_count=513,regular_body_bytes=179480007,
        original_symlink_metadata_count=9,symlinks_followed_or_created=False,
        original_pair=pin(data(PREFIX+"/pair.json")),whole_historical_record_bindings=len(historical),
        explicit_pair_records=428,explicit_two_native_records=240,all_repeated_record_checks=record_count,
        full_original_captured_records=historical,supervised_python_stages=stages,
        original_pair_stdout_projection_exact=True,original_api=pin(whole(D/"original-api.json")[0]),
        original_job_log=pin(log_raw),original_reader_derivation=proof,
        original_reader_actual_result=actual,original_reader_expected_with_only_two_root_paths=expected,
        complete_original_reader_result_equal=True,local_replay_materialization=created,
        historical_inode_and_ctime_fields="Retained and cross-bound between original reports. TAR independently fixes original mode, uid/gid, mtime and complete bytes; local inode/ctime are not historical values.",
        original_interpreter_body_not_in_archive=True,
        new_SOURCE_or_cold_or_candidate_or_Torch_executed=False,
        runtime_qualified=False,numerical_qualification_transferred=False)
    save(D/"complete-original-custody-result.json",result)
    print(json.dumps({k:v for k,v in result.items()if k not in ("full_original_captured_records","supervised_python_stages","original_reader_actual_result","original_reader_expected_with_only_two_root_paths","local_replay_materialization","original_reader_derivation")},sort_keys=True))
if __name__=="__main__":main()
