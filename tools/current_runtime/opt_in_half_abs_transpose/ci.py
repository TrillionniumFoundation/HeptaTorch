#!/usr/bin/env python3
"""Execute the exact dense transposed half-abs image and preserve stage results for CI."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPO = HERE.parents[2]
ORIGINAL = RUNTIME / "opt_in_sign_frac_autograd"
PINS = {
    "candidate/aggregate.hepta": "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd",
    "candidate/native/runtime.hepta": "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd",
    "candidate/native/heptatorch": "efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4",
    "inputs/stack-module-compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "inputs/generator-session-linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}
PREVIOUS = "2561f21a761ae9b19ccb83b1e2c646c6be4407aa2a937e7ec32a75c8867b53f2"
CANDIDATE = "97491bb81ed5ead0a9fb020f3283454925194662d310806dcd4599e3ade83a79"
SOURCE = "ebd6c04de46c99d73817102416341bb5af40acfff7296c9aed542ebec3f979d5"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def run(a):
    assert not sys.flags.optimize
    assert os.environ.get("ATEN_CPU_CAPABILITY") == "avx2"
    assert all(os.environ.get(name) == "1" for name in
               ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"))
    a.output.mkdir(parents=True, exist_ok=False)
    logs = a.output / "stages"
    logs.mkdir()
    prepared = a.prepared_runtime
    for name, expected in PINS.items():
        assert digest(prepared / name) == expected, name

    def stage(name, args):
        argv = list(map(str, args))
        with (logs / (name + ".stdout")).open("wb") as stdout, (logs / (name + ".stderr")).open("wb") as stderr:
            result = subprocess.run(argv, cwd=REPO, stdout=stdout, stderr=stderr, check=False)
        save(logs / (name + ".json"), {"argv":argv,"exit_code":result.returncode})
        if result.returncode:
            sys.stderr.write((logs / (name + ".stderr")).read_bytes()[-8192:].decode(errors="replace"))
            raise RuntimeError(f"{name} failed: {result.returncode}")

    core = [sys.executable,"-I","-S","-B"]
    torch = [a.oracle_python,"-I","-B"]
    parent = prepared / "candidate"
    original_source = parent / "aggregate.hepta"
    previous = a.output / "previous"
    first = a.output / "build1"
    second = a.output / "build2"

    def build(name, directory):
        stage("build-"+name, [*core,RUNTIME / "build.py","--manifest",directory/"source/manifest.json",
              "--source-root",directory/"source","--compiler",prepared/"inputs/stack-module-compiler",
              "--linker",prepared/"inputs/generator-session-linker","--output",directory/"native"])

    pre_half = a.output / "pre-half-source"
    stage("project-sign-frac", [*core,ORIGINAL / "project.py","--parent-source",original_source,
                               "--output",pre_half])
    pre_rank2 = a.output / "pre-rank2-source"
    stage("project-scalar-half", [*core,RUNTIME / "opt_in_half_abs_avx2/project.py",
                                  "--predecessor",pre_half/"aggregate.hepta","--output",pre_rank2])
    stage("project-previous", [*core,RUNTIME / "opt_in_half_abs_rank2/project.py",
                               "--predecessor",pre_rank2/"aggregate.hepta","--output",previous])
    build("previous",previous)
    assert digest(previous/"native/heptatorch")==PREVIOUS

    def candidate(i, directory):
        stage("project-"+i, [*core,HERE/"project.py","--predecessor",previous/"aggregate.hepta",
                             "--output",directory])
        build(i,directory)
        assert digest(directory/"native/heptatorch")==CANDIDATE
        assert digest(directory/"aggregate.hepta")==SOURCE

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda pair:candidate(*pair),[("first",first),("second",second)]))

    def half():
        stage("half-abs-transpose",[*torch,HERE/"qualify.py","--parent",previous/"native/heptatorch",
            "--parent-source",previous/"aggregate.hepta","--build",first/"native",
            "--second-build",second/"native","--install-report",a.install_report,
            "--output",a.output/"half-abs-transpose"])

    def inherited(name):
        command = [*torch,HERE/"replay.py",name,"--repository",REPO,"--build",first/"native",
            "--parent-source",original_source,"--install-report",a.install_report,
            "--output",a.output/("inherited-"+name)]
        if name=="qualify":
            command += ["--parent-build",parent/"native"]
        stage("inherited-"+name,command)

    shapes = ("qualify","mixed","retain","seed_layouts")
    with ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(half)] + [pool.submit(inherited,name) for name in shapes]
        for f in futures:
            f.result()
    rec = json.loads((a.output/"half-abs-transpose/result.json").read_bytes())
    assert rec["status"]=="SCOPED_PASS" and rec["native_sha256"]==CANDIDATE
    assert rec["source_sha256"]==SOURCE
    cases = rec["cases"]
    logical_words = sum(row["words"] for row in cases)
    assert len(cases)==rec["case_count"]==36 and logical_words==rec["words"]==67952
    assert rec["retained"]==[[5,128,257],[6,128,257]]
    legacy = {}
    for name in shapes:
        path = a.output/("inherited-"+name)/"qualification.json"
        v = json.loads(path.read_bytes())
        assert v["status"]=="SCOPED_PASS" and v["native_sha256"]==CANDIDATE
        legacy[name] = {"frames":v["frames"],"report_sha256":digest(path)}
    assert sum(row["frames"] for row in legacy.values())==59810
    assert all(digest(prepared/name)==expected for name,expected in PINS.items())
    result = {"status":"SCOPED_PASS","source_sha256":SOURCE,"native_sha256":CANDIDATE,
        "predecessor_native_sha256":PREVIOUS,"case_count":len(cases),"words":logical_words,
        "focused_report_sha256":digest(a.output/"half-abs-transpose/result.json"),"inherited":legacy,"canonical_credit":False,
        "full_pytorch_rewrite_complete":False}
    save(a.output/"result.json",result)
    print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("prepared-runtime","oracle-python","install-report","output"):
        p.add_argument("--"+name,type=lambda value:Path(value).absolute(),required=True)
    run(p.parse_args())
