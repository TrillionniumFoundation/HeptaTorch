from pathlib import Path
import hashlib,importlib.util,json,stat,sys
C=json.load(sys.stdin)
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary input")
    raw=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
    return raw
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated supervisor")
root=Path(C["root"]);out=root/"native-supervised-v1";out.mkdir(exist_ok=False)
save(out/"config.json",C)
bound={}
def admit(path,want):
    raw=read(path);need(pin(raw)==want,"whole input "+str(path));bound[str(Path(path))]=want;return raw
source=root/"source"
for rel,want in C["source_files"].items():admit(source/rel,want)
admit(root/"source-proof.json",C["source_proof"])
binding=C["binding"]
for key in ("source","native","paired","ce_acceptance"):admit(binding[key]["path"],binding[key]["pin"])
for row in C["ce_comparisons"]:admit(row["path"],row["pin"])
supervisor=Path(C["supervisor"]["path"]);admit(supervisor,C["supervisor"]["pin"])
binding_path=out/"binding.json";save(binding_path,binding);binding_pin=pin(read(binding_path))
spec=importlib.util.spec_from_file_location("original_suite_supervisor",supervisor)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
process=out/"process";process.mkdir()
actual=root/"native-observed-v1"
command=[sys.executable,"-I","-S","-B",str(source/"native/run.py"),"--binding",str(binding_path),"--binding-sha256",binding_pin["sha256"],"--output",str(actual)]
terminal=P.execute(command,process,1800,cwd=str(source/"native"))
save(out/"terminal.json",terminal)
need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not terminal.get("timed_out") and not terminal["running_descendants_after_cleanup"] and not terminal["cleanup_errors"],"complete original native process terminal")
raw=read(actual/"report.json");report=json.loads(raw)
need(report["status"]=="PASS_NATIVE_E2E_OBSERVATION_ONLY" and report["cases"]==12 and report["cycles"]==96 and report["snapshots"]==1044 and not report["failed"],"complete original twelve cases")
for path,want in bound.items():need(pin(read(path))==want,"whole unchanged input")
save(out/"report.json",dict(schema="heptatorch.ce-optimizer12.joint3471.supervised-native.v1",status="PASS_ORIGINAL_TWELVE_NATIVE_CASES_OBSERVATION_ONLY",source=binding["source"]["pin"],native=binding["native"]["pin"],paired=binding["paired"]["pin"],ce_acceptance=binding["ce_acceptance"]["pin"],complete_original_report=pin(raw),cases=12,cycles=96,snapshots=1044,frames=report["frames"],process=terminal,inputs=bound,all_inputs_unchanged=True,numerically_qualified=False,Torch_executed=False,full_pytorch_rewrite_complete=False))
print(json.dumps(dict(status="PASS_ORIGINAL_TWELVE_NATIVE_CASES_OBSERVATION_ONLY",cases=12,cycles=96,snapshots=1044,frames=report["frames"])),flush=True)
