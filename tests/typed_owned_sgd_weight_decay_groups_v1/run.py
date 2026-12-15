#!/usr/bin/env python3
"""Run six native grouped-SGD lifetimes against actual fixed CPU Torch."""
import argparse,hashlib,importlib.util,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def identity(path):
    raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def limit_worker():
    resource.setrlimit(resource.RLIMIT_AS,(512*1024*1024,512*1024*1024))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("binary","output","reference","torch-python","wheel"):
        p.add_argument("--"+name,type=Path,required=name in ("binary","output"))
    p.add_argument("--require-torch",action="store_true");a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert bool(a.reference)!=bool(a.torch_python) and bool(a.torch_python)==bool(a.wheel)
    assert not a.require_torch or a.torch_python is not None
    binary=a.binary.absolute();output=a.output.absolute();output.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    report=dict(schema="heptatorch.typed-owned-weight-decay.groups-native.v1",status="RUNNING",cases=[],
        binary=identity(binary),actual_torch_executed_this_run=False,complete6=False,
        arithmetic_model_executed=False,overflow_exception_state_compatible=False,full_pytorch_rewrite_complete=False)
    try:
        pins={str(HERE/n):identity(HERE/n) for n in ("run.py","case.py","reference.py")}
        build_path=binary.parent/"build.json";runtime=binary.parent/"runtime.hepta"
        build=json.loads(build_path.read_text())
        assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"]
        assert build["native_sha256"]==report["binary"]["sha256"] and build["native_bytes"]==report["binary"]["bytes"]
        assert identity(runtime)["sha256"]==build["source_sha256"]
        pins.update({str(build_path):identity(build_path),str(runtime):identity(runtime)})
        pins.update(build["inputs"])
        assert all(identity(path)==pin for path,pin in pins.items())
        report.update(input_files=pins,source_sha256=build["source_sha256"],functions=build["functions"])
        if a.torch_python:
            path=ROOT/"tests/unified_owned_sgd_v1/gate_support.py"
            assert identity(path)["sha256"]=="1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
            spec=importlib.util.spec_from_file_location("wd_groups_custody",path)
            custody=importlib.util.module_from_spec(spec);spec.loader.exec_module(custody)
            reference=output/"reference"
            report["actual_capture"]=custody.supervise(a.torch_python.absolute(),HERE/"reference.py",
                ["--wheel",a.wheel.absolute()],reference)
            report["actual_torch_executed_this_run"]=True
        else:reference=a.reference.absolute()
        report["actual_reference_path"]=str(reference)
        for dtype in (5,6):
            for count in (0,1,33):
                name=f"d{dtype}-n{count}";rank=64 if count==0 else 5
                argv=[sys.executable,"-I","-S","-B",str(HERE/"case.py"),str(binary),str(output/name),
                    str(dtype),str(count),str(rank),str(reference),report["binary"]["sha256"]]
                proc=None
                with (output/(name+".log")).open("xb") as log:
                    try:
                        proc=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,preexec_fn=limit_worker)
                        code=proc.wait(timeout=120)
                    except BaseException:
                        if proc is not None and proc.poll() is None:
                            os.killpg(proc.pid,signal.SIGKILL);proc.wait()
                        raise
                assert code==0,("native worker failed; see full log",str(output/(name+".log")))
                row=json.loads((output/name/"report.json").read_text())
                assert row["status"]=="PASS_ACTUAL_REFERENCE_WEIGHT_DECAY_GROUPS_DUPLICATE_AND_REFUSALS"
                assert row["actual_reference_compared"] and row["actual_torch_events_compared"]==5
                assert row["all_eight_tables_reclaimed"] and row["exact_owner_refusals"]==14
                assert (row["dtype"],row["count"],row["rank"])==(dtype,count,rank)
                report["cases"].append(dict(id=name,**row));dump(output/"report.json",report)
                print(json.dumps(dict(id=name,status=row["status"],frames=row["frames"])),flush=True)
        assert all(identity(path)==pin for path,pin in pins.items()) and identity(binary)==report["binary"]
        report.update(status="PASS_ACTUAL_REFERENCE_AND_NATIVE_WEIGHT_DECAY_GROUPS",complete6=True,cases_executed=6,
            actual_reference_compared=True,all_inputs_unchanged=True,all_eight_tables_reclaimed=True,
            frames=sum(x["frames"] for x in report["cases"]),
            exact_owner_refusals=sum(x["exact_owner_refusals"] for x in report["cases"]),
            actual_torch_events_compared=sum(x["actual_torch_events_compared"] for x in report["cases"]),
            duplicate_parameter_updates=sum(x["duplicate_parameter_updates"] for x in report["cases"]),
            plain_parameter_updates=sum(x["plain_parameter_updates"] for x in report["cases"]),
            none_parameter_updates=0,full_public_metadata_and_owner_census_compared=True)
    except BaseException as exc:
        report.update(status="FAIL_WEIGHT_DECAY_GROUPS",error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"]=time.monotonic()-start;dump(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases_executed","complete6","frames","exact_owner_refusals","actual_torch_events_compared","actual_torch_executed_this_run")}),flush=True)
if __name__=="__main__":main()
