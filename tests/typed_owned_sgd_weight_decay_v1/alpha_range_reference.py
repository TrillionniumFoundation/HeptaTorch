#!/usr/bin/env python3
"""Actual checked-conversion observations just above Half/BFloat16 maxima."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FROZEN_SHA256="51843a1b7e14c88cae566afcf0fd1a610281574fc11da6777b670900a2d433d8"
CASE_SHA="b1131996331241a827b9aa6d8b9a6f8d69eedb52d027a3799a92bda3923ea72f"
REFERENCE_SHA="e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4"
CUSTODY_SHA="1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
    if not ok:raise AssertionError(message)
def samples(fixtures):
    rows=[]
    for dtype,coefficients in ((5,(0x477fe001,0x477fefff)),(6,(0x7f7f0001,0x7f7f7fff))):
        for count in (0,1,32,33):
            for bits in coefficients:
                r=fixtures.case(dtype,64,count,"above-max-before-midpoint",0.1,True,bits)
                r.update(events=["initial","initial-none-step","bound-0","after-first-attempt"],
                    updates=None,none_steps=1,zero_false_steps=0)
                rows.append(r)
    need(len(rows)==16 and len({r["id"] for r in rows})==16,"complete independent 16")
    if FROZEN_SHA256:need(fixtures.digest(rows)==FROZEN_SHA256,"fixed16 inputs")
    return rows
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wheel",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"use -I -B")
    a.output.mkdir(parents=True,exist_ok=False)
    fixtures=load(HERE/"cases.py","alpha_range_cases")
    reference=load(HERE/"reference.py","alpha_range_core")
    custody_path=ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
    for path,pin in ((HERE/"cases.py",CASE_SHA),(HERE/"reference.py",REFERENCE_SHA),(custody_path,CUSTODY_SHA)):
        need(sha(path.read_bytes())==pin,"immutable dependency "+str(path))
    custody=load(custody_path,"alpha_range_custody");inputs=custody.Inputs()
    paths=(Path(__file__).resolve(),HERE/"cases.py",HERE/"reference.py",custody_path)
    for path in paths:inputs.read(path)
    for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[name]="1"
    torch,helper,anchor,before=custody.actual_torch(inputs,a.wheel.absolute())
    reference.save(a.output/"installed-before.json",before)
    population=samples(fixtures);need(FROZEN_SHA256 and fixtures.digest(population)==FROZEN_SHA256,"frozen16")
    rows=[];p=a.output/"observations.jsonl.gz"
    with gzip.open(p,"wt") as stream:
        for sample in population:
            row=reference.execute_domain(torch,sample,fixtures);rows.append(row)
            stream.write(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n")
    after=helper.installed_members(torch,anchor)
    reference.save(a.output/"installed-after.json",after);need(before==after,"all12567 installed members unchanged")
    inputs.recheck()
    report=dict(schema="heptatorch.typed-owned-sgd-weight-decay.alpha-range-reference.v1",
        status="OBSERVED_ACTUAL_TORCH_ALPHA_RANGE16",cases=len(rows),population_sha256=FROZEN_SHA256,
        observations=dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())),
        source_files={str(path):sha(path.read_bytes()) for path in paths},
        torch_version=str(torch.__version__),torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),
        actual_torch_executed=True,arithmetic_model_executed=False,native_executed=False,
        exact_official_wheel_and_installed_members_verified=True,immutable_members_before_after_equal=True,
        immutable_installed_members=before["count"],wheel=custody.WHEEL,
        constructor_success=sum(row["constructor"]["status"]=="succeeded" for row in rows),
        step_success=sum(row["step"]["status"]=="succeeded" for row in rows),
        step_raised=sum(row["step"]["status"]=="raised" for row in rows),
        process=dict(argv=sys.orig_argv,executable=sys.executable,prefix=sys.prefix))
    reference.save(a.output/"report.json",report)
    print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
