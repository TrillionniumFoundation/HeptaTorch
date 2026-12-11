#!/usr/bin/env python3
"""Capture the four declared Expm C/F pressure-recovery references without running native code."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL=HERE.parent/"expm1_f32_qualification_v1"
PRODUCER="e09b665d23fe3cfe27321acf38c2786a1c4db7432228e2d09eeed3376c113168"
CONTRACT="84312e51c5cd1dc2c8147d19114a95b84d4201189f778110319908d567c7c32f"
def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
    path=Path(path);a=path.lstat()
    need(path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"complete regular source")
    raw=path.read_bytes();z=path.lstat()
    key=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns)
    need(key(a)==key(z) and (pin is None or sha(raw)==pin),"stable whole source bytes")
    return raw
def module(path,pin,name):
    raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def capture(state,output,path,pin):
    raw=read(path,pin);digest=sha(raw)
    row=dict(bytes=len(raw),sha256=digest,snapshot="source-inputs/"+digest+".bin",mode=path.stat().st_mode&0o777)
    need(str(path) not in state["sources"] or state["sources"][str(path)]==row,"one actual source identity")
    dest=output/row["snapshot"]
    if dest.exists():need(read(dest)==raw,"exact repeated source snapshot")
    else:
        with dest.open("xb") as stream:stream.write(raw)
        dest.chmod(0o400)
    state["sources"][str(path)]=row
def run(args):
    need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
         and __debug__ and Path.cwd().resolve()==ROOT and "torch" not in sys.modules,"fixed isolated reference interpreter")
    read(Path(__file__).resolve(),args.expected_reference_sha256)
    inputs=json.loads(read(HERE/"input-contract.json",args.expected_resource_input_sha256))
    need(inputs["schema"]=="heptatorch.expm1-preserve.capacity-resource-inputs.v1"
         and inputs["operator"]=="expm1" and inputs["wire_selector"]==65561 and inputs["graph"]==82
         and inputs["labels"]==["C","F"] and inputs["directions"]==["forward","backward"]
         and inputs["resource_cases"]==4 and inputs["budget_adaptive_retries_allowed"] is False,
         "four complete fixed declared resource inputs")
    need(args.expected_qualifier_sha256==PRODUCER and args.expected_source_contract_sha256==CONTRACT,
         "old actual cold pair is used only for original strict observer admission")
    original=module(ORIGINAL/"qualify.py",PRODUCER,"expm1_capacity_original_full_observer")
    state=None
    try:
        state=original.admit(args)
        strict=state["strict"]
        forward=module(HERE/"forward_resources.py",inputs["local_inputs"]["forward_resources.py"],"expm1_capacity_fixed_forward_reference")
        backward=module(HERE/"backward_resources.py",inputs["local_inputs"]["backward_resources.py"],"expm1_capacity_fixed_backward_reference")
        for name,pin in inputs["local_inputs"].items():capture(state,args.output,HERE/name,pin)
        capture(state,args.output,HERE/"input-contract.json",args.expected_resource_input_sha256)
        strict.dump(args.output/"source-input-manifest.json",state["sources"])
        with args.oracle_lock.open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            torch=strict.start_oracle(state,args.output)
            need(torch.backends.mkldnn.enabled is False,"original strict reference backend")
            results={}
            for label in inputs["labels"]:
                results[label]=dict(forward=forward.resource_reference(torch,strict,label),
                                    backward=backward.backward_resource_reference(torch,strict,label))
                for direction in inputs["directions"]:
                    observed=results[label][direction];declared=inputs["fixtures"][direction]
                    need(observed["seed_layout"]==label and observed["shape"]==declared["shape"]
                         and observed["strides"]==declared["input_strides"]
                         and observed["extent"]==declared["extent"]
                         and observed["seed_strides"]==declared["seed_strides"][label]
                         and observed["output_shape"]==declared["shape"],
                         "all predeclared actual reference geometry")
                    need(observed["source_hex"]==bytes.fromhex("0000003f").hex()*declared["extent"]
                         and observed["seed_raw_hex"]==bytes.fromhex("0000803f").hex()*declared["elements"],
                         "original fixed exact source and seed words")
            custody=strict.finish_oracle(state,args.output)
            for name,pin in inputs["local_inputs"].items():read(HERE/name,pin)
            read(HERE/"input-contract.json",args.expected_resource_input_sha256)
            report=dict(schema="heptatorch.expm1-preserve.capacity-resource-reference.v1",
                status="PASS_FOUR_DECLARED_C_F_RESOURCE_REFERENCES_ONLY",
                input_contract_sha256=args.expected_resource_input_sha256,reference_sha256=args.expected_reference_sha256,
                resource_cases=4,labels=inputs["labels"],directions=inputs["directions"],resources=results,
                reference_custody=custody,source_input_manifest_sha256=sha(read(args.output/"source-input-manifest.json")),
                original_observer_admission_source_sha256=state["profile"]["source_sha256"],
                old_native_image_executed=False,native_executed=False,Torch_executed=True,
                resource_limits_changed=False,resource_qualification_transferred=False,all_inputs_unchanged=True,
                full6394_or42_reexecuted=False,full_pytorch_rewrite_complete=False)
            strict.dump(args.output/"report.json",report)
            print(json.dumps({k:report[k] for k in ("status","resource_cases","input_contract_sha256","reference_sha256")},sort_keys=True),flush=True)
    except BaseException:
        error=traceback.format_exc();cleanup={}
        if state is not None and "wheel" in state:
            try:cleanup["strict_reference_finalization"]=state["strict"].finish_oracle(state,args.output)
            except BaseException:cleanup["strict_reference_finalization_error"]=traceback.format_exc()
        if args.output.is_dir():original.common.dump(args.output/"failure.json",dict(status="FAIL",traceback=error,cleanup=cleanup,native_executed=False))
        raise
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("build","second-build","output","oracle-lock","reference-directory"):p.add_argument("--"+n,type=lambda s:Path(s).resolve(),required=True)
    for n in ("expected-first-build-sha256","expected-second-build-sha256","expected-qualifier-sha256","expected-source-contract-sha256",
              "expected-reference-sha256","expected-resource-input-sha256"):p.add_argument("--"+n,required=True)
    run(p.parse_args())
