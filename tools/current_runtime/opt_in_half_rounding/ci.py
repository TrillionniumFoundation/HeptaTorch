#!/usr/bin/env python3
"""Cold-build and execute all native Half rounding qualifications."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import traceback

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
PINS={
    "candidate/aggregate.hepta":"6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd",
    "candidate/native/runtime.hepta":"6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd",
    "candidate/native/heptatorch":"efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4",
    "inputs/stack-module-compiler":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "inputs/generator-session-linker":"761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")


def run(a):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    a.output.mkdir(parents=True,exist_ok=False)
    logs=a.output/"stages"
    logs.mkdir()
    for name,pin in PINS.items():
        assert sha(a.prepared_runtime/name)==pin,name
    env=dict(os.environ,ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",
             MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")

    def stage(name,args):
        argv=list(map(str,args))
        with (logs/(name+".stdout")).open("wb") as out,(logs/(name+".stderr")).open("wb") as err:
            result=subprocess.run(argv,cwd=REPO,env=env,stdout=out,stderr=err,check=False)
        save(logs/(name+".json"),{"argv":argv,"exit_code":result.returncode})
        if result.returncode:
            sys.stderr.write((logs/(name+".stderr")).read_bytes()[-8192:].decode(errors="replace"))
            raise RuntimeError(f"{name} failed with exit {result.returncode}")

    try:
        core=[sys.executable,"-I","-S","-B"]
        parent=a.prepared_runtime/"candidate"
        stage("source-controls",[*core,HERE/"source_controls.py","--parent-source",parent/"aggregate.hepta",
                                 "--output",a.output/"source-controls.json"])
        for name in ("first","second"):
            dest=a.output/name
            stage("project-"+name,[*core,HERE/"project.py","--parent-source",parent/"aggregate.hepta","--output",dest])
            stage("build-"+name,[*core,HERE.parent/"build.py","--manifest",dest/"source/manifest.json",
                "--source-root",dest/"source","--compiler",a.prepared_runtime/"inputs/stack-module-compiler",
                "--linker",a.prepared_runtime/"inputs/generator-session-linker","--output",dest/"native"])
        stage("qualify",[a.oracle_python,"-I","-B",HERE/"qualify.py",
            "--parent-source",parent/"aggregate.hepta","--parent",parent/"native/heptatorch",
            "--build",a.output/"first/native","--second-build",a.output/"second/native",
            "--install-report",a.install_report,"--output",a.output/"qualification"])
        result=json.loads((a.output/"qualification/report.json").read_bytes())
        assert result["status"]=="SCOPED_PASS" and result["two_cold_builds_identical"]
        assert len(result["resource_controls"])==8 and len(result["unchanged_routes"])==48
        for name,pin in PINS.items():
            assert sha(a.prepared_runtime/name)==pin,name
        save(a.output/"result.json",result)
        print(json.dumps({k:result[k] for k in ("status","cases","words","source_sha256","native_sha256")},sort_keys=True))
    except BaseException:
        save(a.output/"failure.json",{"status":"FAIL","traceback":traceback.format_exc()})
        raise


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime","oracle-python","install-report","output"):
        p.add_argument("--"+name,type=lambda x:Path(x).absolute(),required=True)
    run(p.parse_args())
