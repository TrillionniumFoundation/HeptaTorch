from pathlib import Path
import hashlib,importlib.util,json,stat,sys
C=json.load(sys.stdin)
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole input")
    raw=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return raw
def save(p,value):p.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure comparison supervisor")
root=Path(C["root"]);source=root/"source";out=root/"comparison-supervised-v1";out.mkdir(exist_ok=False);save(out/"config.json",C)
bound={}
def admit(path,want):
    raw=read(path);need(pin(raw)==want,"complete input "+str(path));bound[str(Path(path))]=want;return raw
for rel,want in C["source_files"].items():admit(source/rel,want)
original=json.loads(admit(root/"native-supervised-v1/report.json",C["native_outer"]))
need(original["status"]=="PASS_ORIGINAL_TWELVE_NATIVE_CASES_OBSERVATION_ONLY" and original["cases"]==12 and original["cycles"]==96 and original["snapshots"]==1044,"entire original native run")
admit(root/"native-observed-v1/report.json",original["complete_original_report"])
reference=Path(C["reference"]);ref=json.loads(admit(reference/"report.json",C["reference_outer"]))
admit(reference/"actual-provenance/ce-optimizer-report.json",C["reference_actual"])
supervisor=Path(C["supervisor"]["path"]);admit(supervisor,C["supervisor"]["pin"])
spec=importlib.util.spec_from_file_location("original_suite_supervisor",supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
process=out/"process";process.mkdir();actual=root/"comparison-v1"
command=[sys.executable,"-I","-S","-B",str(source/"native/compare.py"),"--native",str(root/"native-observed-v1"),"--reference",str(reference),"--reference-source",C["reference_source"],"--output",str(actual)]
terminal=P.execute(command,process,1800,cwd=str(source/"native"));save(out/"terminal.json",terminal)
need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not terminal.get("timed_out") and not terminal["running_descendants_after_cleanup"] and not terminal["cleanup_errors"],"whole original comparison terminal")
raw=read(actual/"report.json");d=json.loads(raw)
need(d["status"]=="PASS_E2E_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and not d["differences"] and d["counters"]["tensor_snapshots"]==1044 and d["counters"]["field_comparisons"]==14616,"entire original fourteen-field comparison")
for path,want in bound.items():need(pin(read(path))==want,"all original inputs unchanged")
result=dict(schema="heptatorch.ce-optimizer12.joint3471.supervised-comparison.v1",status="PASS_ORIGINAL_E2E12_NUMERICAL_COMPARISON",cases=12,cycles=96,comparison=pin(raw),counters=d["counters"],policy=d["policy"],differences=0,source=d["source"],native=d["native"],fixed_reference=d["fixed_reference"],original_native_run=original["complete_original_report"],process=terminal,inputs=bound,all_inputs_unchanged=True,fixed_reference_not_reexecuted=True,native_executed_here=False,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
save(out/"report.json",result);print(json.dumps({k:result[k] for k in ("status","cases","cycles","counters","differences")}),flush=True)
