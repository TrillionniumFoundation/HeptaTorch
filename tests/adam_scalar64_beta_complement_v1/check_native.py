"""Execute the entire frozen beta-complement workload on one explicitly pinned HIA ELF."""
import argparse, ctypes, hashlib, json, os, resource, stat, sys, time
from pathlib import Path

def need(v,m):
    if not v: raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary exact input")
    b=path.read_bytes();after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
    return b

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--image",type=Path,required=True);p.add_argument("--image-sha256",required=True)
    p.add_argument("--workload",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original test execution")
    image=read(a.image);workload=read(a.workload)
    need(pin(image)["sha256"]==a.image_sha256,"entire explicitly selected native ELF")
    need(pin(workload)=={"bytes":41083,"sha256":"1a4e384cf1d1704eb4ca7ce19da89c4ae0473b45c8f0d0ea3d3b2622577393c7"},"all290 frozen independent oracle cases")
    w=json.loads(workload)
    need(w["schema"]=="hepta.hia.agent.workload.v1" and len(w["cases"])==290 and w["repetitions"]==1 and w["warmup_iterations"]==0,"complete fixed workload")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(10,10))
    resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    library=ctypes.CDLL(str(a.image.resolve()),mode=os.RTLD_NOW|os.RTLD_LOCAL)
    arities={"adam_scalar64_beta_complement64":1,"adam_scalar64_beta_complement32":1}
    functions={}
    for name,n in arities.items():
        fn=getattr(library,name);fn.argtypes=[ctypes.c_uint64]*n;fn.restype=ctypes.c_uint64;functions[name]=fn
    start=time.monotonic_ns();rows=[];counts={name:0 for name in arities}
    for index,case in enumerate(w["cases"]):
        name=case["function"];args=case["arguments"];expect=case["expected"]
        need(name in functions and len(args)==arities[name] and all(type(x) is int and 0<=x<2**64 for x in args),"entire exact uint64 ABI input")
        need(expect["status"]=="returned" and len(expect["values"])==1 and type(expect["values"][0]) is int,"independent expected result")
        value=int(functions[name](*args));counts[name]+=1
        rows.append({"index":index,"function":name,"arguments_hex":[f"{x:016x}" for x in args],
                     "expected":expect,"observed":{"status":"returned","values":[value]},"matches":value==expect["values"][0]})
    need(counts=={"adam_scalar64_beta_complement64":145,"adam_scalar64_beta_complement32":145},"all binary64 and rounded binary32 complement cases")
    need(read(a.image)==image and read(a.workload)==workload,"whole inputs unchanged after native execution")
    failures=[r["index"] for r in rows if not r["matches"]]
    report={"schema":"heptatorch.adam.scalar64-beta-complement.native-oracle.v1","status":"PASS_ALL290_NATIVE_ORACLE_CASES" if not failures else "FAIL_NATIVE_ORACLE",
            "native":pin(image),"workload":pin(workload),"cases":len(rows),"counts":counts,"failed_indices":failures,"rows":rows,
            "elapsed_ns":time.monotonic_ns()-start,"resource_limits":{"CPU_seconds":10,"address_space_bytes":268435456,"core_dump_bytes":0},
            "Torch_executed":False,"expected_values_computed_by_harness":False,"same_image_full_optimizer_qualified":False,
            "full_PyTorch_rewrite_complete":False}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open("x") as f:f.write(json.dumps(report,indent=2,sort_keys=True)+"\n")
    a.output.chmod(0o644)
    print(json.dumps({"status":report["status"],"cases":len(rows),"failed_indices":failures,"report":pin(read(a.output))}))
    return int(bool(failures))
if __name__=="__main__":raise SystemExit(main())
