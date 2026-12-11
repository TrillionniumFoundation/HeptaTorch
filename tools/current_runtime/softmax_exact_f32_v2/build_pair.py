#!/usr/bin/env python3
"""Run full source admission and two independent cold builds; no numeric execution."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
COMMON="4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b"
BUILDER="9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d"


def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
    if not v:raise ValueError(m)
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name,digest=None):
    raw=path.read_bytes();need(digest is None or sha(raw)==digest,"pinned original producer/reader")
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m


def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","compiler","linker","output"):
        a.add_argument("--"+name,required=True,type=Path)
    args=a.parse_args()
    need(sys.flags.isolated and not sys.flags.optimize,"isolated unoptimized compiler driver")
    args.output.mkdir(parents=True,exist_ok=False)
    logs=args.output/"logs";logs.mkdir()
    processes=[]
    try:
        p=load(HERE/"project.py","softmax_exact1247_cold_projection")
        watched=p.verify_inputs()
        for path,digest in ((RUNTIME/"build.py",BUILDER),(RUNTIME/"unified_cpu/qualify.py",COMMON)):
            watched[path]=p.read(path,digest)
        for name in ("parent_source","fixed858_source","compiler","linker"):
            setattr(args,name,getattr(args,name).resolve(strict=True))
        args.output=args.output.resolve(strict=True)
        logs=args.output/"logs"
        for path in (args.parent_source,args.fixed858_source,args.compiler,args.linker,Path(sys.executable).resolve()):
            watched[path.resolve(strict=True)]=p.read(path)
        snapshots=args.output/"source-inputs";snapshots.mkdir()
        manifest={}
        for path,raw in watched.items():
            digest=sha(raw);target=snapshots/digest
            if target.exists():need(target.read_bytes()==raw,"complete duplicate input bytes")
            else:target.write_bytes(raw)
            manifest[str(path)]=dict(bytes=len(raw),sha256=digest,mode=path.stat().st_mode&0o777,
                snapshot=str(target))
        save(args.output/"source-inputs.json",manifest)
        def stage(name,argv,timeout):
            command=[str(x) for x in argv]
            started=time.monotonic();stdout=logs/(name+".stdout");stderr=logs/(name+".stderr")
            print(json.dumps(dict(stage=name,status="RUNNING")),flush=True)
            with stdout.open("xb") as out,stderr.open("xb") as err:
                result=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                    timeout=timeout,check=False)
            row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=result.returncode,
                seconds=time.monotonic()-started,timeout_seconds=timeout,timed_out=False,
                stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,
                stdout_sha256=sha(stdout.read_bytes()),stderr_sha256=sha(stderr.read_bytes()),
                stdout_EOF=True,stderr_EOF=True)
            processes.append(row);save(logs/(name+".process.json"),row)
            need(result.returncode==0,"actual cold-build stage failed: "+name)
        core=[sys.executable,"-I","-S","-B"]
        preflight_source=p.apply_extension(p.read(args.parent_source,p.PARENT))
        p.generic_parse(preflight_source)
        preflight_path=args.output/"preflight-aggregate.hepta"
        preflight_path.write_bytes(preflight_source)
        stage("frozen-parser-and-partition",[*core,HERE/"preflight.py","--source",preflight_path,
            "--expected-source-sha256",p.sha(preflight_source),"--output",args.output/"generic-preflight"],600)
        stage("source-controls",[*core,HERE/"source_controls.py","--parent-source",args.parent_source,
            "--fixed858-source",args.fixed858_source,"--output",args.output/"source-controls.json"],7200)
        controls=json.loads((args.output/"source-controls.json").read_bytes())
        need(controls["status"]=="PASS_SOURCE_CONTROLS_ONLY" and controls["source_sha256"]==p.SOURCE
             and controls["functions"]==p.function_count() and controls["corrupted_candidates"]==1030
             and controls["production_refusals"]==2060 and controls["inherited111_executions"]==1
             and controls["all_inputs_unchanged"] is True
             and controls["local_controls"]["corrupted_candidates"]==46
             and controls["protocol_controls"]["corrupted_candidates"]==58
             and controls["inherited_controls"]["corrupted_candidates"]==926
             and controls["inherited_controls"]["local_controls"]["corrupted_candidates"]==65
             and controls["inherited_controls"]["inherited_controls"]["corrupted_candidates"]==861,
             "all1030 actual full-source variants and original111 exactly once before either cold build")
        stage("complete-source-projection",[*core,HERE/"project.py","--parent-source",args.parent_source,
            "--fixed858-source",args.fixed858_source,"--output",args.output/"candidate"],1800)
        projection=json.loads((args.output/"candidate/projection.json").read_bytes())
        need(projection["functions"]==p.function_count() and projection["complete_source_inverse_chain_verified"],
            "full actual source ancestry before compiling")
        common=load(RUNTIME/"unified_cpu/qualify.py","softmax_exact1247_original_build_admission",COMMON)
        builds=[];physical={}
        for number in (1,2):
            directory=args.output/("native-"+str(number))
            stage("cold-build-"+str(number),[*core,RUNTIME/"build.py",
                "--manifest",args.output/"candidate/source/manifest.json",
                "--source-root",args.output/"candidate/source","--compiler",args.compiler,"--linker",args.linker,
                "--output",directory],1800)
            built,inputs=common.admit_build(ROOT,directory)
            need(built==json.loads((directory/"build.json").read_bytes())
                 and built["status"]=="PASS_NATIVE_BUILD_ONLY"
                 and built["source_sha256"]==projection["source_sha256"]
                 and built["functions"]==built["complete_core_bodies_matched"]==p.function_count()
                 and built["objects_reused"] is False and built["all_inputs_unchanged"] is True
                 and len(built["processes"])==len(built["units"])+1,
                 "full original generic physical build admission")
            for path,raw in inputs.items():
                need(path not in physical or physical[path]==raw,"same physical input across builds")
                physical[path]=raw
            builds.append(built)
        need(builds[0]["units"]==builds[1]["units"] and builds[0]["native_sha256"]==builds[1]["native_sha256"],
            "complete ordered source/object records and ELF identity agree")
        files=["runtime.hepta","heptatorch"]
        for unit in builds[0]["units"]:files.extend((unit["name"]+".hepta",unit["name"]+".o"))
        comparisons=[]
        for name in files:
            left,right=[args.output/label/name for label in ("native-1","native-2")]
            raw=left.read_bytes();need(raw==right.read_bytes(),"complete two-cold output bytes")
            x,y=left.stat(),right.stat();need((x.st_dev,x.st_ino)!=(y.st_dev,y.st_ino),"distinct actual output files")
            comparisons.append(dict(name=name,bytes=len(raw),sha256=sha(raw),independent_file_identity=True,
                complete_bytes_equal=True))
        need(all(path.read_bytes()==raw for path,raw in {**watched,**physical}.items()),"all original inputs unchanged")
        report=dict(schema="heptatorch.softmax-exact1247.two-cold.v2",status="PASS_TWO_COLD_BUILDS_ONLY",
            source_sha256=projection["source_sha256"],native_sha256=builds[0]["native_sha256"],functions=p.function_count(),
            units=len(builds[0]["units"]),native_tool_processes=sum(len(b["processes"]) for b in builds),
            build_sha256=[sha((args.output/label/"build.json").read_bytes()) for label in ("native-1","native-2")],
            cold_directories=[str(args.output/label) for label in ("native-1","native-2")],
            source_projection_sha256=sha((args.output/"candidate/projection.json").read_bytes()),
            source_controls_sha256=sha((args.output/"source-controls.json").read_bytes()),
            full_byte_comparisons=comparisons,original_generic_reader_sha256=COMMON,
            original_generic_reader_modified=False,processes=processes,source_inputs=manifest,
            objects_reused=False,native_runtime_executed=False,Torch_executed=False,
            numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
        save(args.output/"report.json",report)
        print(json.dumps({key:report[key] for key in ("status","source_sha256","native_sha256","functions",
            "units","native_tool_processes","build_sha256")},sort_keys=True),flush=True)
    except BaseException:
        save(args.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes,
            native_runtime_executed=False,numerical_qualification_transferred=False))
        raise


if __name__=="__main__":main()

