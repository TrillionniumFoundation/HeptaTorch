#!/usr/bin/env python3
"""Qualify the unchanged original owned SGD21 gate on the exact fresh2191 image.

The original v1 and the seven v2 wrappers are unchanged. This outer process
adds complete source/build/private-installation custody and validates the
actual 42 worker receipts. It neither supplies optimizer results nor changes
the original false historical-custody fields.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback

ROOT=Path("/data/heptatorch-1b03-owned-sgd2191-v1")
SOURCE=ROOT/"source"
PREP=ROOT/"preparation"
BUILD=Path("/data/heptatorch-1b03-unified2191-build-v1")
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
PYTHON=PREFIX/"bin/python3.12"
WHEEL=PREFIX/"pytorch-reference-wheel.whl"
PACKAGE=SOURCE/"tests/unified_owned_sgd_stream_v2"
BINARY=BUILD/"fresh/native/heptatorch"
SOURCE_SHA="e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
NATIVE_SHA="7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
CHECKER_SHA="3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954"
FIXED_STREAM_SHA="514b118bb2cff49404d0afb14d4022e44014ea7161657b09b2517cc1eb35f012"
SELECTED=list(range(1,14))+[15,18,19]

def need(v,m):
    if not v:
        raise AssertionError(m)

def physical(s):
    return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}

def identity(path,*,metadata=False):
    path=Path(path)
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary singly linked input: "+str(path))
    digest,size=hashlib.sha256(),0
    with path.open("rb") as stream:
        for block in iter(lambda:stream.read(1<<20),b""):
            digest.update(block);size+=len(block)
    after=path.lstat()
    need(physical(before)==physical(after) and size==after.st_size,"whole stable input: "+str(path))
    result=dict(bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(after.st_mode))
    if metadata:
        result["physical"]=physical(after)
    return result

def raw(path):
    pin=identity(path)
    value=Path(path).read_bytes()
    need(len(value)==pin["bytes"] and hashlib.sha256(value).hexdigest()==pin["sha256"],"complete reread")
    return value

def json_read(path):
    return json.loads(raw(path))

def dump(path,value):
    with Path(path).open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write("\n")

def unpack(value):
    if isinstance(value,dict) and value.get("status")=="fulfilled":
        return unpack(value["value"])
    if isinstance(value,dict) and value.get("structuredContent") is not None:
        return value["structuredContent"]
    if isinstance(value,dict) and isinstance(value.get("content"),list):
        return json.loads("".join(x["text"] for x in value["content"] if x["type"]=="text"))
    return value

def authority(status,streams,job):
    a,s=unpack(status),unpack(streams)
    need(a["job_id"]==s["job_id"]==job and a["state"]=="succeeded" and a["exit_code"]==0
         and a["output_complete"] and a["output_durable"] and a["terminal_publication_confirmed"]
         and not a["timed_out"] and not a["cancelled"],"actual upstream outer process")
    for channel in ("stdout","stderr"):
        row=s[channel]
        value=bytes.fromhex(row["bytes_hex"])
        need(row["offset"]==0 and row["next_offset"]==row["size"]==len(value) and row["eof"]
             and value.decode()==row["text"],"complete actual upstream stream and EOF")
    return dict(job_id=job,state=a["state"],exit_code=a["exit_code"],complete_streams=True)

def exact_inventory(root,expected):
    found=set()
    for directory,subdirs,files in os.walk(root):
        need(not any((Path(directory)/name).is_symlink() for name in subdirs),"ordinary complete input directories")
        for name in files:
            p=Path(directory)/name
            relative=str(p.relative_to(root))
            need(relative in expected,"unexplained input file: "+str(p))
            need(identity(p)=={k:expected[relative][k] for k in ("bytes","sha256","mode")},"whole pinned input: "+str(p))
            found.add(relative)
    need(found==set(expected),"complete file census: "+str(root))
    return dict(files=len(found),bytes=sum(v["bytes"] for v in expected.values()),complete_census_and_bytes_and_modes=True)

def private_inventory():
    files={}
    for directory,subdirs,names in os.walk(PREFIX):
        need(not any((Path(directory)/name).is_symlink() for name in subdirs),"private ordinary directories")
        for name in names:
            need(not name.endswith((".pyc",".pyo")),"private executable source without bytecode")
            p=Path(directory)/name
            files[str(p.relative_to(PREFIX))]=identity(p,metadata=True)
    need(len(files)==17482,"entire current private installation, no missing or extra files")
    return files

def import_exact(path,name,expected):
    body=raw(path)
    need(hashlib.sha256(body).hexdigest()==expected,"exact complete support source")
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    exec(compile(body,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module

def need_process(receipt,directory,argv):
    need(receipt["argv"]==list(map(str,argv)) and receipt["started"] and receipt["exit_code"]==0
         and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt.get("timed_out",False)
         and not receipt["forced_cleanup"] and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"],"complete successful owned process tree")
    for channel in ("stdout","stderr"):
        pin=identity(directory/("runner."+channel))
        need(pin["bytes"]==receipt[channel+"_bytes"] and pin["sha256"]==receipt[channel+"_sha256"],"complete supervised child stream")

def validate_worker(root,phase,group,index):
    suffix=str(index).zfill(2)
    case=root/"native"/group/("case-"+suffix)
    directory=root/"workers"/("native-"+group+"-"+suffix) if phase=="native" else root/"pure"/group/("case-"+suffix)
    receipt=json_read(directory/"capture-process.json")
    report=json_read(directory/"report.json")
    argv=["/usr/bin/python3.12","-I","-S","-B",str(PACKAGE/"worker.py"),"--phase",phase,
          "--group",group,"--index",str(index),"--binary",str(BINARY),
          "--expected-native-sha",NATIVE_SHA,"--reference",str(ROOT/"reference"),
          "--case-directory",str(case),"--output",str(directory)]
    need(receipt["argv"]==report["process"]["argv"]==argv and receipt["started"] and receipt["exit_code"]==0
         and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["timed_out"],"whole original actual worker receipt")
    for channel in ("stdout","stderr"):
        pin=identity(directory/("capture."+channel))
        need({k:pin[k] for k in ("bytes","sha256")}==receipt[channel],"whole original worker stream")
    producer=identity(PACKAGE/"worker.py")
    need(receipt["producer"]=={k:producer[k] for k in ("bytes","sha256")},"exact actual worker producer")
    need(report["observer_address_limit_bytes"]==768<<20 and report["phase"]==phase and report["group"]==group
         and report["index"]==index and report["selected_new_native_sha256"]==NATIVE_SHA
         and report["final_eight_table_reclamation"] and report["complete_structural_observations_retained"],"original worker limits and complete lifetime")
    wanted="PASS_COMPLETE_ORIGINAL_NATIVE_CASE_ON_CURRENT_IMAGE" if phase=="native" else "PASS_COMPLETE_ORIGINAL_PREDICATES_ON_CURRENT_CAPTURE"
    need(report["status"]==wanted,"original complete worker success")
    if phase=="pure":
        need(report["complete_case_report_equal"] and report["complete_original_transport_and_event_bytes_consumed"],"every original pure predicate and full raw consumption")
    return dict(phase=phase,group=group,index=index,report=identity(directory/"report.json"),
                process=identity(directory/"capture-process.json"),frames=report["frames"],
                full_Owner_captures=report["full_Owner_captures"],final_eight_table_reclamation=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("reference","native"),required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12),"unoptimized isolated outer coordinator")
    os.umask(0o077)
    payload=json.loads(sys.stdin.buffer.read())
    out=ROOT/"execution"/args.phase
    out.mkdir(parents=True,exist_ok=False)
    for fd,name in ((1,"stdout"),(2,"stderr")):
        stream=os.open(str(out/name),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        os.dup2(stream,fd);os.close(stream)
    dump(out/"input.json",payload)
    (out/"driver.py").write_text(payload["source"])
    report=dict(schema="heptatorch.owned-sgd2191.full-outer-qualification.v1",status="RUNNING",
                phase=args.phase,source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,
                original_source_commit="f2dec02a73dd5c9d00f3eda3c33b09a230d31e56",
                strict_stream_source_commit="66805aef2a2f4fb99840d431e91d0e106183fe72",
                original_historical_custody_fields_rewritten=False,
                public_reference_installation_modified=False,full_pytorch_rewrite_complete=False,
                argv=sys.orig_argv,started_monotonic=time.monotonic(),errors=[])
    def progress(label):
        with (out/"progress.jsonl").open("a") as stream:
            stream.write(json.dumps(dict(phase=args.phase,event=label,elapsed_seconds=time.monotonic()-report["started_monotonic"]),sort_keys=True)+"\n")
    source_inventory=build_inventory=before_private=None
    S=None
    try:
        report["stage_authority"]=authority(payload["stage_authority"],payload["stage_streams"],"1a2796ea618-10ced-1d393")
        prep=json_read(PREP/"report.json")
        need(prep["status"]=="PASS_COMPLETE_INDEPENDENT_SGD_SOURCE_STAGE_AND_ORIGINAL_BUILD_BINDING_ONLY"
             and prep["complete_fresh_build_files"]==527 and prep["all_original_base_sources_unchanged"]
             and prep["original_v1_package_unchanged"] and prep["entire_original_adapter_byte_inverse"],"whole independent staged source admission")
        source_inventory=json_read(PREP/"source-files.json")
        build_inventory=json_read(BUILD/"fresh-build-inventory.json")
        need(identity(BUILD/"fresh-build-inventory.json")["sha256"]=="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825","entire original527 build manifest")
        report["source_before"]=exact_inventory(SOURCE,source_inventory)
        report["build_before"]=exact_inventory(BUILD/"fresh",build_inventory)
        need(identity(PACKAGE/"stream_store.py")["sha256"]==FIXED_STREAM_SHA,"actual controlled strict adapter")
        need(identity(BINARY)["sha256"]==NATIVE_SHA,"same actual selected2191 image")
        need(identity(MANIFEST)["bytes"]==7667504 and identity(MANIFEST)["sha256"]=="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3","whole private-copy provenance")
        need(os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize>=10*(1<<30),"complete independent output capacity")
        S=import_exact(SOURCE/"tests/current_runtime_process.py","sgd2191_original_supervisor",SUPERVISOR_SHA)
        checker=SOURCE/"tests/common2019_base270_v1/reference.py"
        need(identity(checker)["sha256"]==CHECKER_SHA,"complete unchanged private checker")
        def run(label,argv,timeout):
            directory=out/label;directory.mkdir(exist_ok=False)
            progress(label+"-started")
            receipt=S.execute(list(map(str,argv)),directory,timeout,cwd=str(SOURCE),mirror_stderr=False)
            need_process(receipt,directory,argv)
            progress(label+"-completed")
            return receipt
        before_private=private_inventory()
        dump(out/"private-files-before.json",before_private)
        before_output=out/"installation-before.json"
        report["installation_before_process"]=run("installation-before",[PYTHON,"-I","-B",checker,"--prefix",PREFIX,"--manifest",MANIFEST,"--output",before_output],1200)
        before=json_read(before_output)
        need(before["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and before["installation_files"]==17482
             and before["wheel_members"]==12567 and before["copied_dependency_and_python_files"]==4914
             and before["complete_wheel_member_bytes_and_modes_verified"],"complete actual private installation")
        if args.phase=="reference":
            argv=["/usr/bin/python3.12","-I","-S","-B",PACKAGE/"collect.py","--torch-python",PYTHON,
                  "--wheel",WHEEL,"--output",ROOT/"reference"]
            report["actual_process"]=run("actual-reference",argv,1800)
            actual=json_read(ROOT/"reference/report.json")
            need(actual["status"]=="PASS_ACTUAL_TORCH_ORIGINAL24_AND_LONG5_REFERENCE"
                 and (actual["original_cases"],actual["long_schedules"],actual["long_steps"])==(24,5,288)
                 and actual["actual_torch_executed"] and actual["complete_private_reference_custody"] is False
                 and actual["original_private_collector_executed"] is False,"unchanged original actual reference scope and honest fields")
            sys.path.insert(0,str(PACKAGE))
            spec=importlib.util.spec_from_file_location("gate_support",PACKAGE/"gate_support.py")
            G=importlib.util.module_from_spec(spec);sys.modules["gate_support"]=G
            exec(compile(raw(PACKAGE/"gate_support.py"),str(PACKAGE/"gate_support.py"),"exec"),G.__dict__)
            inputs=G.Inputs();manifest,specification=G.frozen(inputs)
            reader=G.module(PACKAGE/"reference_input.py","sgd2191_complete_actual_reference_reader",inputs)
            original,schedules,binding=reader.read(inputs,ROOT/"reference",manifest,specification)
            inputs.recheck()
            need(len(original)==24 and len(schedules)==5 and binding["long_steps"]==288,"complete reference raw records")
            report.update(actual_reference_binding=binding,original_reference_cases=24,long_schedules=5,long_steps=288,native_executed=False,Torch_executed=True)
        else:
            reference_outer=json_read(ROOT/"execution/reference/report.json")
            need(reference_outer["status"]=="PASS_COMPLETE_PRIVATE_TORCH_ORIGINAL24_AND_LONG5_REFERENCE","new complete outer reference qualification")
            report["reference_authority"]=authority(payload["reference_authority"],payload["reference_streams"],payload["reference_job"])
            argv=["/usr/bin/python3.12","-I","-S","-B",PACKAGE/"run.py","--binary",BINARY,
                  "--expected-source-sha",SOURCE_SHA,"--expected-native-sha",NATIVE_SHA,
                  "--reference",ROOT/"reference","--torch-python",PYTHON,"--wheel",WHEEL,"--output",ROOT/"native"]
            report["actual_process"]=run("actual-native21",argv,10800)
            actual=json_read(ROOT/"native/report.json")
            need(actual["status"]=="PASS_UNIFIED_OWNED_SGD16_AND_LONG5_ACTUAL_TORCH"
                 and actual["actual_native_executed"] and actual["actual_torch_comparison"] and actual["pure_replay_complete"]
                 and actual["original_numerical_metadata_owner_predicates_unchanged"]
                 and actual["complete_private_reference_custody"] is False and actual["Version_exceptions_allowed"]==0
                 and actual["typed_optimizer_support_claimed"] is False
                 and actual["counts"]["original16"]==16 and actual["counts"]["schedule5"]==5 and actual["counts"]["steps"]==288
                 and actual["counts"]["native_children"]==21,"full unchanged original native21 final acceptance")
            workers=[validate_worker(ROOT/"native",phase,group,index)
                     for group,indices in (("original16",SELECTED),("schedule5",range(1,6)))
                     for index in indices for phase in ("native","pure")]
            need(len(workers)==42 and len({(r["phase"],r["group"],r["index"])for r in workers})==42,"all42 exact original workers")
            dump(out/"complete42-worker-receipts.json",workers)
            need([r["steps"]for r in actual["groups"]["schedule5"]]==[64,64,64,64,32],"all288 long steps")
            last=json_read(ROOT/"native/native/schedule5/case-05/case-report.json")
            need(last["prefix"]["retained_count"]==300 and len(last["prefix"]["actual_tokens"])==300
                 and len(last["steps"])==32,"entire original300-prefix case")
            report.update(native_executed=True,Torch_executed=True,actual_native_report=identity(ROOT/"native/report.json"),
                          counts=actual["counts"],complete_workers=42,numeric_queries=actual["numeric_queries"],
                          compared_values=actual["compared_values"],max_absolute_error=actual["max_absolute_error"],
                          all_original_numeric_metadata_Version_Owner_reclamation_predicates_preserved=True,
                          complete_300_prefix_case=True)
    except BaseException as error:
        report["errors"].append(dict(stage="actual-phase",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        if S is not None and before_private is not None:
            try:
                directory=out/"installation-after";directory.mkdir(exist_ok=False)
                target=out/"installation-after.json"
                argv=[PYTHON,"-I","-B",SOURCE/"tests/common2019_base270_v1/reference.py","--prefix",PREFIX,"--manifest",MANIFEST,"--output",target]
                receipt=S.execute(list(map(str,argv)),directory,1200,cwd=str(SOURCE),mirror_stderr=False)
                need_process(receipt,directory,argv)
                report["installation_after_process"]=receipt
                after_private=private_inventory()
                dump(out/"private-files-after.json",after_private)
                need(after_private==before_private,"all17482 private bytes, modes and physical identities unchanged")
                need(json_read(out/"installation-before.json")==json_read(target),"whole complete private custody equal")
                need(identity(MANIFEST)["sha256"]=="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3","private provenance unchanged")
                report.update(complete_private_installation_before_after_verified=True,private_files=17482,immutable_wheel_members=12567,
                              original_complete_custodian_used=True,all_private_bytes_modes_and_physical_metadata_unchanged=True,
                              private_file_census_before=identity(out/"private-files-before.json"),
                              private_file_census_after=identity(out/"private-files-after.json"))
            except BaseException as error:
                report["errors"].append(dict(stage="private-after",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        for label,root,pins in (("source_after",SOURCE,source_inventory),("build_after",BUILD/"fresh",build_inventory)):
            if pins is not None:
                try:
                    report[label]=exact_inventory(root,pins)
                    need(report[label]==report[label.replace("_after","_before")],"complete source/build before-after equality")
                except BaseException as error:
                    report["errors"].append(dict(stage=label,type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        report["elapsed_seconds"]=time.monotonic()-report["started_monotonic"]
        if not report["errors"]:
            report["status"]="PASS_COMPLETE_PRIVATE_TORCH_ORIGINAL24_AND_LONG5_REFERENCE" if args.phase=="reference" else "PASS_COMPLETE_OWNED_SGD21_ALL42_WORKERS_ACTUAL_TORCH_AND_FULL_CUSTODY"
        else:
            report["status"]="FAIL_OWNED_SGD2191_OUTER_QUALIFICATION"
        dump(out/"report.json",report)
        print(json.dumps(dict(status=report["status"],phase=args.phase,errors=report["errors"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
    return 0 if not report["errors"] else 1

if __name__=="__main__":
    raise SystemExit(main())
