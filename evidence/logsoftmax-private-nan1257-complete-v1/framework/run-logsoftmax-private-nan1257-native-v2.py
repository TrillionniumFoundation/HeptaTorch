#!/usr/bin/env python3
"""One fixed full-runtime build and the unchanged original 345 arithmetic-driver observations."""
import hashlib, importlib.util, json, os, stat, subprocess, sys, time, traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
T=R/"tools/current_runtime"
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/logsoftmax-private-nan-native-source-payload-v1.json")
PAYLOAD_SHA="b67f73f838cc0eb7af74e1bd3a0406faf6ecc416b66a1521ff35d331700c3f79"
OUT=B/"logsoftmax-private-nan1257-native-v2"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
PARENT="ec1122ce3e4cc61ab7b28d09bba167f57b6f525a1e75af65c97e95b9c247fb00"
BUILD_SHA="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"
PARTITION_SHA="72dfb4337b84d810e28d5fa664198200001783d860a230e027906890e20685d4"
TOOLS=B/"integrated-view-saved1177/cold-v1/two-cold/native-1/toolchain"
COMPILER=TOOLS/"stack-module-compiler"
LINKER=TOOLS/"stack-linker-session"
COMPILER_SHA="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
OBSERVER_SHA="1e17a95657269433765721e1734d75b11a4a103a9632096fa1669357e47c3b17"
FIXTURE_SHA="bd9bc74ba12300674eaa26eb91888bc65ffb84957c989f941b06d089729603ee"
DRIVER_SHA="316e29afacd0bc960363bc8873f419d8f4d4b4f79f92e8167b9540dafdb8e32e"
INPUTS={}
def need(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate JSON key: "+key)
        result[key]=value
    return result
def obj(raw): return json.loads(raw,object_pairs_hook=unique)
def read(path,pin=None,size=None):
    path=Path(path)
    need(not path.is_symlink(),"regular non-symlink input: "+str(path))
    with path.open("rb") as f:
        before=os.fstat(f.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single-link regular input: "+str(path))
        raw=f.read();after=os.fstat(f.fileno())
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==
         (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),
         "input unchanged during complete read: "+str(path))
    need(len(raw)==before.st_size and (size is None or len(raw)==size),"complete input length: "+str(path))
    need(pin is None or sha(raw)==pin,"complete input SHA: "+str(path))
    return raw
def bind(path,pin=None,size=None):
    path=Path(path);raw=read(path,pin,size)
    need(path not in INPUTS or INPUTS[path]==raw,"bound bytes changed: "+str(path))
    INPUTS[path]=raw
    return raw
def emit(path,value):
    path=Path(path)
    with path.open("x",encoding="utf-8") as f:
        f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
    raw=read(path)
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec"),m.__dict__)
    return m
def inventory():
    return {str(path):{"bytes":len(raw),"sha256":sha(raw)} for path,raw in sorted(INPUTS.items(),key=lambda x:str(x[0]))}
def inputs_unchanged():
    for path,raw in INPUTS.items():
        need(read(path)==raw,"input changed after complete execution: "+str(path))
def main():
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized Python")
    need("torch" not in sys.modules,"no new Torch execution")
    OUT.mkdir(parents=True,exist_ok=False)
    (OUT/"coordinator-logs").mkdir()
    started=time.monotonic()
    report={"schema":"heptatorch.logsoftmax-private-nan.fixed-native-arithmetic.v1",
            "status":"PREPARING","source_sha256":SOURCE,"parent_source_sha256":PARENT,
            "functions":1257,"processes":[],"full_runtime_executed":False,
            "owner_protocol_qualified":False,"autograd_qualified":False,
            "full_pytorch_rewrite_complete":False,"two_cold_pair_performed":False,
            "source800_complete_inverse_rerun":False,"torch_executed":False}
    def run(stage,argv,timeout):
        print("stage="+stage,flush=True)
        log=OUT/"coordinator-logs"
        outp=log/(stage+".stdout");errp=log/(stage+".stderr")
        stamp=time.monotonic()
        record={"stage":stage,"argv":[str(x) for x in argv],"timeout_seconds":timeout}
        report["processes"].append(record)
        emit(log/(stage+".intent.json"),record)
        with outp.open("xb") as output,errp.open("xb") as error:
            process=subprocess.run([str(x) for x in argv],cwd=R,stdout=output,stderr=error,
                env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"},timeout=timeout)
        stdout=read(outp);stderr=read(errp)
        record.update(exit_code=process.returncode,elapsed_seconds=time.monotonic()-stamp,
            stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(stdout),stderr_bytes=len(stderr),
            stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),
            stdout_path=str(outp),stderr_path=str(errp))
        emit(log/(stage+".receipt.json"),record)
        need(process.returncode==0 and not stderr,"actual native stage refused: "+stage)
        return record
    try:
        bind(Path(__file__))
        payload=obj(bind(PAYLOAD,PAYLOAD_SHA))
        need(payload["source_sha256"]==SOURCE and payload["parent_source_sha256"]==PARENT,"payload identities")
        directory=Path(payload["directory"])
        need(directory==T/"logsoftmax_lastdim_nan_words_f32","new isolated production directory")
        rows=payload["files"];need(len(rows)==15,"complete 15-file source payload")
        names=[r["name"] for r in rows]
        need(len(set(names))==15 and set(names)=={
            "project.py","project-derivation.json","source-derivation.json","source-contract.json",
            "origin/softmax_group.hepta","origin/softmax_forward_group.hepta",
            "softmax_group.hepta","softmax_forward_group.hepta",
            "native_logsoftmax_lastdim_nan_maximum.hepta","native_logsoftmax_lastdim_nan_sub.hepta",
            "observe_native.py","fixture.py","native_driver.hepta","fixed-evidence.json","README.md"},
            "exact source inventory")
        source=bind(payload["source_path"],SOURCE,4172009)
        parent=bind(payload["parent_source_path"],PARENT,4169746)
        data={}
        for row in rows:
            role=Path(row["name"])
            need(not role.is_absolute() and ".." not in role.parts,"relative source role")
            raw=row["text"].encode()
            need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"complete payload file")
            if row.get("origin"):
                origin=row["origin"]
                if "path" in origin:
                    need(set(origin)<= {"path","sha256","unchanged_entire_file"} and "sha256" in origin,
                         "exact local file provenance domain")
                    need(bind(origin["path"],origin["sha256"])==raw,"unchanged original whole source: "+row["name"])
                else:
                    expected_git={"repository_path":"tools/current_runtime/logsoftmax_lastdim_sleef_log_f32/project.py",
                        "commit":"5cc5965a0d7eac9a9a690da59a33034c14555239",
                        "sha256":"14cfd0cd7357288ce70b5de2b58dead0fce82e8e4b543212047360fb68917b4e"}
                    need(row["name"]=="project.py" and origin==expected_git,
                         "only the exact whole-project Git provenance is not a local unchanged file")
                    ancestry=obj(next(x["text"].encode() for x in rows if x["name"]=="project-derivation.json"))
                    need(ancestry["original_commit"]==origin["commit"]
                         and ancestry["original_repository_path"]==origin["repository_path"]
                         and ancestry["original_sha256"]==origin["sha256"]
                         and sha(ancestry["whole_original_project"].encode())==origin["sha256"],
                         "entire original project bytes bound to the fixed Git provenance")
            data[row["name"]]=raw
        evidence=obj(data["fixed-evidence.json"])
        for key in ("model","model_actual_authority","structural","structural_actual_authority","reference","requests","old_draft_failure"):
            e=evidence[key];bind(e["path"],e["sha256"],e["bytes"])
        need(sha(data["observe_native.py"])==OBSERVER_SHA and sha(data["fixture.py"])==FIXTURE_SHA
             and sha(data["native_driver.hepta"])==DRIVER_SHA,"original driver, fixture, observer byte identity")
        derivative=obj(data["project-derivation.json"])
        old=derivative["whole_original_project"].encode()
        need(sha(old)==derivative["original_sha256"],"full original project pin")
        reconstructed=old
        for edit in derivative["edits"]:
            before=edit["before"].encode();after=edit["after"].encode()
            need(reconstructed.count(before)==edit["count"]==1,"unique whole-project derivation anchor")
            reconstructed=reconstructed.replace(before,after,1)
        need(reconstructed==data["project.py"] and sha(reconstructed)==derivative["derived_sha256"],"complete forward project derivation")
        recovered=reconstructed
        for edit in reversed(derivative["edits"]):
            after=edit["after"].encode();before=edit["before"].encode()
            need(recovered.count(after)==1,"unique inverse project anchor")
            recovered=recovered.replace(after,before,1)
        need(recovered==old,"entire original project inverse")
        contract=obj(data["source-contract.json"])
        need(contract["source_sha256"]==SOURCE and contract["functions"]==1257
             and contract["native_executed"] is False and contract["full800_source_inverse_executed"] is False,
             "source-only qualification declaration")
        need(set(contract["source_files"])==set(data)-{"source-contract.json"},"exact contract source census")
        for name,pin in contract["source_files"].items():need(sha(data[name])==pin,"source contract identity")
        need(not directory.exists() and not directory.is_symlink(),"create-only production directory")
        stage=directory.with_name(directory.name+".preparing-v1")
        stage.mkdir(parents=True,exist_ok=False)
        for name,raw in data.items():
            path=stage/name;path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as f:f.write(raw)
            path.chmod(0o644)
        p=module(stage/"project.py","private_nan_source_project_staged")
        need(p.construct(parent)==source and p.recover_parent(source)==parent,"whole 1255 parent source inverse")
        need(set(str(x.relative_to(stage)) for x in stage.rglob("*") if x.is_file())==set(data),"staged entire source census")
        stage.rename(directory)
        p=module(directory/"project.py","private_nan_source_project")
        need(p.construct(parent)==source and p.recover_parent(source)==parent,"final source whole inverse")
        for name,raw in data.items():need(bind(directory/name)==raw,"installed production source bytes")
        preparation={"status":"PASS_COMPLETE15_SOURCE_BYTES_PROJECT_INVERSE_AND_PARENT1255_INVERSE_ONLY",
            "source_sha256":SOURCE,"project_sha256":sha(data["project.py"]),
            "source_contract_sha256":sha(data["source-contract.json"]),"parent_source_sha256":PARENT,
            "functions":1257,"original_functions_unchanged":1253,"changed_functions":list(p.CHANGED),
            "added_functions":list(p.ADDED),"source_files":{name:{"bytes":len(raw),"sha256":sha(raw)} for name,raw in sorted(data.items())},
            "native_executed":False,"full800_source_inverse_executed":False}
        emit(OUT/"source-preparation.json",preparation)
        (OUT/"aggregate.hepta").write_bytes(source)
        bind(OUT/"aggregate.hepta",SOURCE)
        bind(T/"build.py",BUILD_SHA);bind(T/"partition.py",PARTITION_SHA)
        bind(R/"tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
        bind(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
        bind(T/"source/units/owners.hepta","867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86")
        bind(COMPILER,COMPILER_SHA);bind(LINKER,LINKER_SHA)
        usage=os.statvfs(B)
        emit(OUT/"resource-observation.json",{"free_bytes":usage.f_bavail*usage.f_frsize,
            "free_inodes":usage.f_favail,"cpu_count":os.cpu_count(),
            "note":"Recorded for this independent build; no alteration to the separate two-cold admission."})
        run("fixed-complete-partition",[PURE,"-I","-S","-B",T/"partition.py",
            "--runtime",OUT/"aggregate.hepta","--name","logsoftmax-private-nan-1257",
            "--prefix","logsoftmaxnan1257","--output",OUT/"source"],600)
        partition=obj(bind(OUT/"source/partition.json"))
        manifest=obj(bind(OUT/"source/manifest.json"))
        need(partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and partition["source_sha256"]==SOURCE
             and partition["functions"]==1257,"actual complete partition identity")
        run("fixed-full-runtime-native-build",[PURE,"-I","-S","-B",T/"build.py",
            "--manifest",OUT/"source/manifest.json","--source-root",OUT/"source",
            "--compiler",COMPILER,"--linker",LINKER,"--output",OUT/"full-native-build"],3600)
        build=obj(bind(OUT/"full-native-build/build.json"))
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==SOURCE
             and build["functions"]==1257 and build["compiler_sha256"]==COMPILER_SHA
             and build["linker_sha256"]==LINKER_SHA and build["link_exit"]==0
             and build["all_inputs_unchanged"] is True and build["objects_reused"] is False
             and build["result_executable_executed"] is False,"fixed complete actual native build")
        need(len(build["units"])==partition["units_planned"]==len(manifest["units"])
             and build["units_planned"]==len(build["units"]),"all actual physical units")
        for entry,actual in zip(manifest["units"],build["units"]):
            need(entry["name"]==actual["name"] and entry["sha256"]==actual["source_sha256"]
                 and actual["compiler_exit"]==0 and actual["compiler_stderr_bytes"]==0,
                 "each entire fixed compiler unit")
        for process in build["processes"]:
            need(process["started"] is True and process["exit_code"]==0 and process["stdout_EOF"]
                 and process["stderr_EOF"] and process["stderr_bytes"]==0,"all compiler/linker receipts")
        bind(OUT/"full-native-build/heptatorch",build["native_sha256"],build["native_bytes"])
        run("unchanged-original345-arithmetic-observer",[PURE,"-I","-S","-B",directory/"observe_native.py",
            "--workspace",B,"--reference",evidence["reference"]["path"],
            "--parent-source",payload["parent_source_path"],"--output",OUT/"original345"],1800)
        observed=obj(bind(OUT/"original345/report.json"))
        actual_parent=obj(bind(OUT/"original345/parent/report.json"))
        actual_candidate=obj(bind(OUT/"original345/candidate/report.json"))
        need(observed["status"]=="OBSERVED_NATIVE_LOGSOFTMAX_FORWARD_CANDIDATE"
             and observed["source_sha256"]==SOURCE and observed["parent_source_sha256"]==PARENT
             and observed["frames_per_image"]==345 and observed["requests_sha256"]==evidence["requests"]["sha256"]
             and observed["requests_bytes"]==51134976 and observed["script_sha256"]==OBSERVER_SHA
             and observed["fixture_source_sha256"]==FIXTURE_SHA and observed["driver_source_sha256"]==DRIVER_SHA,
             "original native arithmetic fixture scope")
        need(observed["candidate_total_exact"]==345 and observed["candidate_boundary_bit_different_cases"]==0
             and observed["candidate_non_nan_different_cases"]==0
             and observed["candidate_finite_regression_exact"]==45
             and observed["parent_finite_regression_exact"]==45,
             "strict all345 original bit comparisons and original45 finite subset")
        need(actual_parent["source_sha256"]==PARENT and actual_parent["frame_count"]==345
             and actual_parent["bit_exact_cases"]==135 and actual_parent["non_nan_different_cases"]==0,
             "real old parent135/210 strict failure baseline retained")
        need(actual_candidate["source_sha256"]==SOURCE and actual_candidate["frame_count"]==345
             and actual_candidate["bit_exact_cases"]==345 and actual_candidate["non_nan_different_cases"]==0,
             "new machine code all original345 exact")
        for label,item in (("parent",actual_parent),("candidate",actual_candidate)):
            need(len(item["cases"])==345 and len(item["commands"])==3,"all original cases/processes")
            for command in item["commands"]:
                need(command["exit_code"]==0 and command["stdout_EOF"] and command["stderr_EOF"]
                     and command["stderr_bytes"]==0,"original native compile/link/execute full receipts")
            need(all(x["outer_groups_unchanged"] and x["fixture_error"]==0 and x["kernel_return"]==1 for x in item["cases"]),
                 "original complete outer rows and actual kernel returns")
            if label=="candidate":need(all(x["bit_equal"] and not x["differing_elements"] for x in item["cases"]),"every strict raw-word comparison")
            bind(OUT/"original345"/label/"forward-kernels",item["native_sha256"],item["native_bytes"])
        need(observed["full_streams_consumed"] and observed["all_outer_groups_unchanged"] and observed["all_bound_inputs_unchanged"],
             "entire original stream and unchanged captured inputs")
        need(not observed["full_runtime_executed"] and not observed["owner_protocol_qualified"]
             and not observed["autograd_qualified"],"no enlarged native qualification scope")
        inputs_unchanged()
        emit(OUT/"input-manifest.json",inventory())
        report.update(status="PASS_FIXED_FULL_RUNTIME_BUILD_AND_ORIGINAL345_NATIVE_ARITHMETIC_REPLAY_ONLY",
            project_sha256=preparation["project_sha256"],source_contract_sha256=preparation["source_contract_sha256"],
            preparation_sha256=sha(read(OUT/"source-preparation.json")),
            partition_report_sha256=sha(read(OUT/"source/partition.json")),
            build_report_sha256=sha(read(OUT/"full-native-build/build.json")),
            complete_runtime_native_sha256=build["native_sha256"],
            complete_runtime_native_bytes=build["native_bytes"],complete_runtime_compiled=True,
            independent_complete_runtime_builds=1,units=len(build["units"]),
            original_arithmetic_driver_unchanged=True,arithmetic_driver_native_executed=True,
            arithmetic_observation_report_sha256=sha(read(OUT/"original345/report.json")),
            parent_native_sha256=actual_parent["native_sha256"],candidate_native_sha256=actual_candidate["native_sha256"],
            parent_exact_cases=135,parent_original_nan_bit_failure_cases=210,candidate_exact_cases=345,
            candidate_word_differences=0,original_finite_regression_exact_cases=45,
            frames_per_arithmetic_image=345,all_inputs_unchanged=True,
            input_manifest_sha256=sha(read(OUT/"input-manifest.json")),elapsed_seconds=time.monotonic()-started)
        emit(OUT/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","source_sha256","functions","units",
            "complete_runtime_native_sha256","candidate_native_sha256","candidate_exact_cases",
            "candidate_word_differences","original_finite_regression_exact_cases",
            "full_runtime_executed","owner_protocol_qualified","autograd_qualified")},sort_keys=True),flush=True)
    except BaseException as error:
        report.update(status="FAIL",exception_type=type(error).__name__,exception=str(error),
            traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started)
        emit(OUT/"failure.json",report)
        raise
if __name__=="__main__": main()
