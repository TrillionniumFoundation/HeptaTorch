#!/usr/bin/env python3
"""Verify the complete official hosted f41 artifact without rerunning a process."""
from pathlib import Path, PurePosixPath
import argparse, gzip, hashlib, io, json, os, statistics, sys, tarfile, zipfile
ZIP_SHA="1b3985a8faae086a2fa6dc9ad3cf2de60b630a8a8f6f4d88c8c69b518989fb90"
INNER_SHA="ca11474bb920cc661e0046b93afec8accf2c6574b8b7e0dbca62aa1db708de9b"
ROOT="bitmap-strength-50122988033-1/"
NATIVE=ROOT+"native/"
PLAN=ROOT+"source-plan/"
PARENT="02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"
CANDIDATE="ea982e7c0b34f79bb26450e7cb152f68badf5b0990d8873c1dce908d4b96a1aa"
INPUT={"bytes":13600076,"sha256":"ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100"}
OUTPUT={"bytes":10674176,"sha256":"b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893"}
def need(v,m):
    if not v: raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def simple(row):return {k:row[k] for k in ("bytes","sha256")}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated assertion-enabled pure reader")
    raw=args.artifact.read_bytes()
    need(len(raw)==39277878 and sha(raw)==ZIP_SHA,"complete official GitHub artifact")
    need(raw[-22:-18]==b"PK\x05\x06" and raw[-2:]==b"\0\0","complete final ZIP boundary")
    with zipfile.ZipFile(io.BytesIO(raw))as z:
        need(z.namelist()==["bitmap-strength-complete-originals-50122988033-1.tar.gz"],"entire outer archive namespace")
        inner=z.read(z.infolist()[0])
    need(len(inner)==39277654 and sha(inner)==INNER_SHA,"whole inner gzip with original ZIP CRC")
    # Read to gzip EOF independently, including trailer CRC/size and final TAR padding.
    tar_sha=hashlib.sha256();tar_bytes=0;tail=b""
    with gzip.GzipFile(fileobj=io.BytesIO(inner))as stream:
        while block:=stream.read(1<<20):
            tar_sha.update(block);tar_bytes+=len(block);tail=(tail+block)[-10240:]
    need(tar_bytes%10240==0 and tail.endswith(b"\0"*1024),"complete padded TAR EOF")
    files={};jsons={};small={};directories={};names=set()
    with tarfile.open(fileobj=io.BytesIO(inner),mode="r|gz")as tar:
        for m in tar:
            n=m.name.rstrip("/")
            p=PurePosixPath(n)
            need(n not in names and not p.is_absolute() and ".." not in p.parts and p.as_posix()==n,"safe unique full original TAR name")
            names.add(n)
            if m.isdir():
                directories[n]=m.mode;continue
            need(m.isfile() and not m.issym() and not m.islnk() and not m.sparse,"regular complete original TAR files only")
            stream=tar.extractfile(m);h=hashlib.sha256();size=0
            preserve=n.endswith((".json",".proc-stat.bin"));parts=[]
            while block:=stream.read(1<<20):
                h.update(block);size+=len(block)
                if preserve:parts.append(block)
            need(size==m.size,"whole file including EOF")
            files[n]=dict(bytes=size,sha256=h.hexdigest(),mode=m.mode)
            if preserve:
                content=b"".join(parts)
                if n.endswith(".json"):jsons[n]=json.loads(content)
                else:small[n]=content
    need(len(names)==229 and len(files)==179 and len(directories)==50
         and sum(r["bytes"] for r in files.values())==194265635,"entire original archive census")
    custody=[]
    for prefix in (PLAN,NATIVE):
        record=jsons[prefix+"custody.json"]
        originals={n[len(prefix):]:r for n,r in files.items()if n.startswith(prefix) and n!=prefix+"custody.json"}
        need(record["schema"]=="heptatorch.linker-lookup-hoist.complete-original-custody.v1"
             and record["every_original_read_twice"] is True
             and record["self_exclusions"]==["custody.json"]
             and set(record["files"])==set(originals)
             and record["file_count"]==len(originals)
             and record["complete_bytes"]==sum(r["bytes"]for r in originals.values()),"complete original custody domain")
        for name,expected in record["files"].items():
            need(originals[name]=={k:expected[k]for k in ("bytes","sha256","mode")},"whole original custody bytes and mode")
            physical=expected["physical"]
            need(physical["st_size"]==expected["bytes"] and physical["st_mode"]&0o7777==expected["mode"]
                 and physical["st_ino"]>0 and physical["st_nlink"]==1,"original physical observation fields")
        custody.append(dict(directory=prefix,files=len(originals),bytes=record["complete_bytes"]))
    plan=jsons[PLAN+"report.json"];report=jsons[NATIVE+"report.json"]
    need(plan["status"]=="PASS_FIXED_BITMAP_SOURCE_PLAN_ONLY" and plan["new_native_processes"]==0
         and plan["all_complete_inputs_unchanged"] is True,"complete original source-only phase")
    need(report["status"]=="PASS_FOUR_NEW_HIA_BUILDS_AND_SIX_EXACT_REQUESTS"
         and report["actual_build_processes"]==4 and report["actual_comparison_processes"]==6
         and report["new_native_processes"]==10 and report["all_complete_inputs_unchanged"] is True
         and report["candidate_identity_separately_locked"] is True
         and report["source_inverse"] is True and report["source_controls_executed"] is True,
         "ten actual original native processes and fixed whole-source inverse")
    for v in (plan,report):
        need(v["inherited_fixed_files"]==21 and v["new_fixed_files"]==4
             and v["full_pytorch_rewrite_complete"] is False
             and v["application_executed"] is False and v["original96_reexecuted"] is False
             and v["old_numerical_qualification_transferred"] is False,
             "unchanged qualification scope")
        prefix = PLAN if v is plan else NATIVE
        origin_root = "/home/runner/work/_temp/" + prefix
        checkout_root = "/home/runner/work/HeptaTorch/HeptaTorch/producer/"
        for origin, value in v["inputs"].items():
            if origin.startswith(origin_root):
                captured = prefix + origin[len(origin_root):]
                capture_mode = value["mode"]
            elif origin == report["source_controls"]["argv"][0]:
                captured = NATIVE + "source-controls/actual-python.bin"
                capture_mode = 0o644
            else:
                need(origin.startswith(checkout_root), "explicit complete source-input origin")
                relative = origin[len(checkout_root):]
                captured = prefix + "original-inputs/" + (
                    "actual-runner.py" if relative == "tools/ci/linker_bitmap_strength_v1/run.py" else relative)
                capture_mode = 0o400
            need(files[captured] == dict(bytes=value["bytes"], sha256=value["sha256"], mode=capture_mode),
                 "entire original input and explicitly retained snapshot mode")
    need(report["exact_input"]==INPUT and report["exact_output"]==OUTPUT
         and report["exact_order"]==["parent","candidate","candidate","parent","parent","candidate"],"exact original request and paired order")
    for role,digest in (("parent",PARENT),("candidate",CANDIDATE)):
        need(simple(files[NATIVE+"products/"+role+"-linker"])==dict(bytes=450560,sha256=digest),"exact newly built linker image")
    labels=["compile-parent","link-parent","compile-candidate","link-candidate",
            "01-parent","02-candidate","03-candidate","04-parent","05-parent","06-candidate"]
    need([r["label"]for r in report["processes"]]==labels,"complete actual original process order")
    births=set()
    for index,row in enumerate(report["processes"]):
        directory=NATIVE+"processes/"+row["label"]+"/"
        request=jsons[directory+"request.json"];terminal=jsons[directory+"terminal.json"]
        need(terminal==row and row["started"] is True and row["exit_code"]==0
             and row["actual_executable_observed"] is True and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["timed_out"] is False and row["stderr"]["bytes"]==0 and row["shell"] is False
             and row["environment"]=={"PATH":""},"full actual terminal and EOF")
        for key in ("argv","cwd","deadline_seconds","environment","input","label","shell","tool"):
            need(request[key]==row[key],"unchanged actual process request")
        need(row["deadline_seconds"]==(120 if index<4 else 30)
             and 0<row["elapsed_seconds"]<=row["deadline_seconds"],"unchanged original native deadline")
        for label,key in (("input.bin","input"),("stdout.bin","stdout"),("stderr.bin","stderr"),
                          ("birth.proc-stat.bin","birth"),("actual-exe.bin","actual_proc_exe")):
            need(simple(files[directory+label])==row[key],"entire original process payload")
        need(row["actual_proc_exe"]==row["tool"],"observed executed image equals original selected tool")
        birth=small[directory+"birth.proc-stat.bin"];parts=birth[birth.rfind(b")")+2:].split()
        identity=(int(birth.split(b" ",1)[0]),int(parts[19]))
        need(identity==(row["pid"],row["start_ticks"]) and int(parts[1])==row["parent_pid"] and identity not in births,"actual unique PID starttime and parent birth")
        births.add(identity)
        if index>=4:
            need(row["input"]==INPUT and row["stdout"]==OUTPUT,"all six complete exact inputs and outputs")
            comparison=jsons[directory+"comparison.json"]
            need(comparison["exact_original_output"] is True and comparison["expected_output"]==OUTPUT
                 and comparison["original_deadline_seconds"]==30 and comparison["variant"]==report["exact_order"][index-4],"original exact comparison")
    control=report["source_controls"];d=NATIVE+"source-controls/"
    need(control==jsons[d+"terminal.json"] and control["started"] is True and control["exit_code"]==0
         and control["stdout_EOF"] is True and control["stderr_EOF"] is True
         and control["stderr"]["bytes"]==0 and control["timed_out"] is False
         and control["deadline_seconds"]==60 and control["native_or_reference"] is False,"separate actual complete source controls")
    for filename,key in (("actual-python.bin","actual_python"),("birth.proc-stat.bin","birth"),("stdout.bin","stdout"),("stderr.bin","stderr")):
        need(simple(files[d+filename])==control[key],"complete actual source-control payload")
    need((control["pid"],control["start_ticks"])not in births,"separate source control process")
    controls=jsons[d+"report.json"]
    need(controls["status"]=="PASS_BOTH_CHANGED_BLOCKS_AND_THREE_EFFECT_MUTATIONS"
         and controls["full_effect_comparisons"]==14560 and controls["matched_bounds_faults"]==13680
         and controls["matched_branches"]==880 and controls["finite_exhaustive_arithmetic_values"]==65536
         and len(controls["negative_controls"])==3 and all(r["complete_effect_mismatch"]for r in controls["negative_controls"]),
         "whole-block effects and independent negative controls")
    need(len(report["results"])==6, "complete six-result population")
    values={role:[]for role in ("parent","candidate")}
    for row,result,role in zip(report["processes"][4:],report["results"],report["exact_order"]):
        need(result["exact_output"] is True and result["variant"]==role and result["pid"]==row["pid"]
             and result["start_ticks"]==row["start_ticks"] and result["elapsed_seconds"]==row["elapsed_seconds"],
             "whole actual performance observation")
        values[role].append(row["elapsed_seconds"])
    medians={k:statistics.median(v)for k,v in values.items()}
    need(medians["parent"]==report["parent_median_seconds"]
         and medians["candidate"]==report["candidate_median_seconds"]
         and medians["parent"]/medians["candidate"]==report["host_specific_ratio"],"host-specific medians independently recomputed")
    result=dict(schema="heptatorch.bitmap-strength.hosted-complete-readback.v1",
        status="PASS_ALL_ORIGINAL_HOSTED10_BYTES_AND_RECEIPTS",
        actual_reader=dict(pid=os.getpid(),ppid=os.getppid(),argv=list(sys.orig_argv),python_sha256=sha(Path(sys.executable).resolve().read_bytes())),
        run_id=50122988033,attempt=1,head_sha="3196d989fc5a84d2b95c2e19e352dce88e1ef9c6",
        artifact_id=17150765087,official_zip_bytes=len(raw),official_zip_sha256=sha(raw),
        inner_gzip_bytes=len(inner),inner_gzip_sha256=sha(inner),complete_tar_bytes=tar_bytes,complete_tar_sha256=tar_sha.hexdigest(),
        original_files=len(files),original_directories=len(directories),original_bytes=sum(r["bytes"]for r in files.values()),
        actual_builds=4,actual_exact_requests=6,actual_native_births=len(births),complete_original_custody=custody,
        original_deadlines_unchanged=True,all_exact_outputs=OUTPUT,all_raw_process_payloads_verified=True,
        all_member_SHA256_modes_CRC_EOF_verified=True,source_effect_comparisons=14560,source_negative_controls=3,
        parent_median_seconds=medians["parent"],candidate_median_seconds=medians["candidate"],
        host_specific_ratio=medians["parent"]/medians["candidate"],
        native_executed_by_this_reader=False,application_executed=False,original96_reexecuted=False,
        old_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False,
        files=files,directories=directories)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in result.items()if k not in("files","directories")},sort_keys=True),flush=True)
if __name__=="__main__":main()
