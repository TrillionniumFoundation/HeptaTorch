#!/usr/bin/env python3
"""Execute the complete original-domain publication source proof, never native."""
import gzip,hashlib,json,os,shutil,sys,time,traceback,types
from pathlib import Path
OUT=Path("/tmp/HeptaTorch-fma3395-full35-publish-domain-v1")
ROOT=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository")
ACTUAL=Path("/tmp/HeptaTorch-f32-tanh-vjp-fma-paired-v1/build/composed/aggregate.hepta")
CANONICAL=ROOT/"tools/current_runtime/source/runtime.hepta"
BASE=ROOT/"tools/current_runtime/successor_image16_v1"
HERE=Path(__file__).resolve().parent
PINS={
"command_dispatch.py":(33843,"753fb63c8a8e0315864338a6b395a03cc0da4cec0cc2859a87936dd0db5102b5"),
"command_routes_basis.py":(30035,"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"),
"bounded_guard.py":(12301,"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6")}
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    need(p.resolve(strict=True)==p and not p.is_symlink(),"canonical physical path")
    a=p.stat();b=p.read_bytes();z=p.stat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(a.st_nlink==1 and all(getattr(a,k)==getattr(z,k) for k in fields),"whole stable single-link input")
    return b,dict(path=str(p),bytes=len(b),sha256=sha(b),physical={k:getattr(z,k) for k in fields})
def module(path,expected,name):
    raw,row=physical(path);need((len(raw),sha(raw))==expected,"complete fixed Python source: "+str(path))
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m,row
def main():
    started=time.monotonic();os.umask(0o022)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated unoptimized source interpreter")
    need(sys.version_info[:2]==(3,12),"original CPython3.12 semantics")
    mem=[x.split() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")]
    need(len(mem)==1 and mem[0][2]=="kB" and int(mem[0][1])*1024>=2<<30 and shutil.disk_usage("/tmp").free>=2<<30,"original two GiB source reserves")
    need(not OUT.exists(),"create-only source evidence")
    OUT.mkdir();inputs={};report=dict(schema="heptatorch.fma3395.original-publish-domain.actual.v1",status="RUNNING_SOURCE_ONLY",native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False)
    def save(): (OUT/"report.json").write_bytes(enc(report))
    save();failed=False
    try:
        helpers={}
        for name,pin in PINS.items():
            m,row=module(BASE/name,pin,"_fma3395_original_"+name[:-3]);helpers[name]=m;inputs[str(BASE/name)]=row
        dispatch=helpers["command_dispatch.py"];basis=helpers["command_routes_basis.py"];guard=helpers["bounded_guard.py"]
        proof,row=module(HERE/"outer_publish.py",(18321,"fcfed2d7479d9f63ac5d0adfa3a972d34caefee5b879a68c29e8b2ecd9b7374a"),"_fma3395_complete_publish_proof")
        inputs[str(HERE/"outer_publish.py")]=row
        actual,ar=physical(ACTUAL);canonical,cr=physical(CANONICAL);inputs[str(ACTUAL)]=ar;inputs[str(CANONICAL)]=cr
        need((len(actual),sha(actual))==(11117679,"b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"),"whole repaired3395 source")
        need(sha(canonical)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","whole original800 source")
        current=dispatch.functions(actual);old=dispatch.functions(canonical)
        need((len(current),len(old))==(3395,800),"complete source populations")
        value=proof.prove(current,old,basis,guard,dispatch)
        need(value["success_cases"]==480 and value["failure_cases"]==600 and value["proven_selector_closure"]["readonly_closures"]["complete_functions"]==31 and value["status"]=="PASS_CONDITIONAL_SOURCE_DOMAIN_ONLY","complete source domain result")
        raw=enc(value);(OUT/"complete-proof.json").write_bytes(raw);compressed=gzip.compress(raw,mtime=0);(OUT/"complete-proof.json.gz").write_bytes(compressed)
        controls=[]
        for name,before,after in (
            ("int64mm2962_publish",b'"function":"ranknf64legacy3_previous_int64mm2962_publish"',b'"function":"publish_tensor"'),
            ("ranknf64suffix_local",b'{"value":4}',b'{"value":3}'),
            ("ranknmm_restore_v1_publish",b'{"value":32}',b'{"value":31}')):
            bad=dict(current);need(before in bad[name],"control is a real full-body mutation")
            bad[name]=bad[name].replace(before,after,1);need(bad[name]!=current[name],"control differs")
            try:proof.prove(bad,old,basis,guard,dispatch)
            except (AssertionError,ValueError) as e:controls.append(dict(function=name,reason=str(e),actual_sha256=sha(current[name]),damaged_sha256=sha(bad[name])))
            else:raise ValueError("changed whole wrapper must reject")
        report.update(status="PASS_COMPLETE_ORIGINAL_PUBLISH_SOURCE_DOMAIN_ONLY",success_cases=480,failure_cases=600,complete_proof=dict(bytes=len(raw),sha256=sha(raw),gzip=dict(bytes=len(compressed),sha256=sha(compressed))),corruption_controls=controls)
    except BaseException:
        failed=True;report.update(status="FAIL_COMPLETE_SOURCE_PROOF_RETAINED",error=traceback.format_exc());print(report["error"],file=sys.stderr,flush=True)
    finally:
        try:
            for path,row in inputs.items():need(physical(Path(path))[1]==row,"complete fixed input unchanged")
            report["all_complete_inputs_unchanged"]=True
        except BaseException:failed=True;report["readback_error"]=traceback.format_exc()
        report["inputs"]=inputs;report["elapsed_seconds"]=time.monotonic()-started;save()
        print(json.dumps({k:v for k,v in report.items() if k not in ("inputs","corruption_controls")},sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())
