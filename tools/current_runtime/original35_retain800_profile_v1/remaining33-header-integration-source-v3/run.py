"""Supervise the explicit three bindings and all unchanged original33 source gates."""
import argparse,hashlib,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
CANDIDATE=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v2/candidate")
PRIOR=Path("/tmp/HeptaTorch-original35-retain800-ai395-command-integration-v1/actual-v1")
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644)
def facts(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"complete independent regular source")
    h=hashlib.sha256();count=0
    with p.open("rb")as f:
        while b:=f.read(1<<20):h.update(b);count+=len(b)
    t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)and count==s.st_size,"stable entire source")
    return dict(bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode))
def source_gate(expected):
    b=(HERE/"source-lock.json").read_bytes();need(pin(b)["sha256"]==expected,"complete frozen outer source lock")
    j=json.loads(b);need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(j["files"])|{"source-lock.json"},"complete locked source closure")
    for n,want in j["files"].items():need(facts(HERE/n)==want,"every frozen original and derived source")
    priorlock=(HERE/"basis-header-v2-source-lock.json").read_bytes();need(pin(priorlock)["sha256"]=="72fc3822542d7b71d5239a11c17da7ff335f51f9572fbb298825e1ed7fffab3e","whole frozen source-v2 lock retained")
    priorrun=(HERE/"basis-header-v2-run.py").read_bytes();need(pin(priorrun)["sha256"]=="6423c6b9062626a295bb3877c11d28151afe81a7728cc3fe0808da23bca2eca5","whole preceding failed controller retained")
    inverse=json.loads((HERE/"prelaunch-order-inverse-v3.json").read_bytes());current=(HERE/"run.py").read_bytes()
    need(pin(current)["sha256"]==inverse["derived_sha256"]and pin(priorrun)["sha256"]==inverse["original_sha256"],"complete explicit controller inverse endpoints")
    for e in reversed(inverse["replacements"]):
        before,after=e["before"].encode(),e["after"].encode();need(e["count"]==1 and current.count(after)==1,"unique complete controller inverse");current=current.replace(after,before,1)
    need(current==priorrun,"all original controller bytes and all budgets recovered")
    for name,want in json.loads(priorlock)["files"].items():
        p=HERE/("basis-header-v2-run.py"if name=="run.py"else name);need(facts(p)==want,"all119 preceding frozen sources retained without a source substitution")
    return b
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--expected-source-lock-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"unchanged exact CPython3.12.16 contract")
    lock=source_gate(a.expected_source_lock_sha256);prior7=(PRIOR/"report.json").read_bytes();prior206=(PRIOR/"integrated/report.json").read_bytes()
    need(pin(prior7)==dict(bytes=3842,sha256="c36d8812e3b00c09d6be0941291db4e39f8a5ce7653105861819d603f115f63e")and pin(prior206)==dict(bytes=2703852,sha256="f490c2a9a22b92310eed498345c615f89710f1de0a8793062cea2590c813fa06"),"all complete original predecessor actual reports")
    gate=json.loads(prior7);basis=json.loads(prior206)
    need(gate["status"]=="PASS_ALL_SEVEN_ORIGINAL_SOURCE_STAGES_ONLY"and gate["blocked_stages"]==0 and gate["original_stages"]==7,"old seven-gate result remains exact, not transferred to new source")
    need(basis["status"]=="PASS_COMPLETE_COMMAND_SOURCE_INTEGRATION_ONLY"and basis["source_sha256"]==SOURCE and basis["native_sha256"]==IMAGE and basis["all206_original_files_verified"]and basis["actual_original_runtime_inverses_executed"]==52 and basis["unchanged_original_files"]==154,"complete original206 predecessor identity and inverse")
    process=(HERE/"basis-full33/basis-process.py").read_bytes();need(pin(process)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")and(Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v1/candidate")/"tests/current_runtime_process.py").read_bytes()==process,"unchanged original process supervisor")
    P=types.ModuleType("remaining33_original_supervisor");P.__file__=str(HERE/"basis-full33/basis-process.py");sys.modules[P.__name__]=P;exec(compile(process,P.__file__,"exec",dont_inherit=True,optimize=0),P.__dict__)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);controls=out/"controls";controls.mkdir();terminals=[]
    def execute(name,argv,cwd,bound):
        c=controls/name;c.mkdir();put(c/"request-intent.json",enc(dict(argv=argv,cwd=str(cwd),timeout_seconds=bound)))
        t=P.execute(argv,c,bound,cwd=cwd);put(c/"terminal.json",enc(t));terminals.append(dict(name=name,**t))
        return bool(t["started"]and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0 and not any(t.get(k)for k in BAD)),t["exit_code"]
    complete,code=execute("complete-three-source-bindings",[sys.executable,"-I","-S","-B",str(HERE/"integrate.py"),"--output",str(out/"integrated")],HERE,1200)
    integration_ok=complete and code==0;row=None;unchanged=False;proof=None
    if integration_ok:
        proof=json.loads((out/"integrated/report.json").read_bytes())
        need(proof["status"]=="PASS_ALL206_COMPLETE_INVERSES_AND_COPIED_ORIGINAL_REFERENCE_INPUTS_ONLY"
             and proof["all206_original_files_verified"]is True and proof["actual_original_runtime_inverses_executed"]==52
             and proof["unchanged_original_files"]==154 and proof["root_basis_files"]==basis["derived_files"]
             and proof["source_sha256"]==SOURCE and proof["native_sha256"]==IMAGE,"all206 full inverses and unchanged predecessor source/image before actual original33")
        actual={p.relative_to(CANDIDATE).as_posix():facts(p)for p in sorted(CANDIDATE.rglob("*"))if p.is_file()}
        need(actual==proof["derived_files"],"whole new candidate source and original reference inputs")
        need((CANDIDATE/"tests/current_runtime_process.py").read_bytes()==process,"same complete original process supervisor after independent candidate creation")
        entry=CANDIDATE/"tools/current_runtime/successor_admission/preflight_original.py";original=(HERE/"basis-full33/basis-preflight-original.py").read_bytes()
        need(pin(original)==dict(bytes=16124,sha256="d78109e3f3cfc40621a6ba5812059bce5bcf8de846dec5cc56bee91e4c2d6478")and entry.read_bytes()==original,"whole unchanged original33 entry and all predicates")
        put(out/"source-admission-before.json",enc(dict(complete_candidate_files=actual,previous_original7=pin(prior7),complete206_integration=pin((out/"integrated/report.json").read_bytes()),source_lock=pin(lock),original33_entry=pin(original),original_supervisor=pin(process),Torch_executed=False,native_executed=False)))
        complete,code=execute("all-original33-source-gates",[sys.executable,"-I","-S","-B",str(entry),"--output",str(out/"original33")],CANDIDATE,1800)
        path=out/"original33/report.json"
        if path.is_file():row=json.loads(path.read_bytes())
        unchanged={p.relative_to(CANDIDATE).as_posix():facts(p)for p in sorted(CANDIDATE.rglob("*"))if p.is_file()}==actual
        need(unchanged,"entire candidate, every expected source and all reference inputs unchanged through original33")
    census=row is not None and len(row["stages"])==33 and row["original_case_count"]==16365 and row["original_group_count"]==35 and row["mandatory_f64_cases"]==1124 and row["mandatory_f64_sessions"]==1175 and row["source_sha256"]==SOURCE and row["native_sha256"]==IMAGE
    passed=integration_ok and complete and code==0 and census and row["status"]=="PASS_SOURCE_ADMISSION_ONLY"and row["failures"]==[]
    need(source_gate(a.expected_source_lock_sha256)==lock and(PRIOR/"report.json").read_bytes()==prior7 and(PRIOR/"integrated/report.json").read_bytes()==prior206,"all frozen source and prior actual evidence unchanged")
    result=dict(schema="heptatorch.original35.remaining33-supervised-complete-source-gates.v1",status="PASS_ALL_ORIGINAL33_SOURCE_GATES_ONLY"if passed else"FAIL_ACTUAL_ORIGINAL33_SOURCE_GATES",integration_complete=integration_ok,terminals=terminals,original_integration_child_seconds=1200,original_full33_child_seconds=1800,original_outer_seconds=3600,original_stage_count=len(row["stages"])if row else None,failures=row["failures"]if row else None,all_candidate_files_unchanged=unchanged,all_original_denominators_preserved=bool(census),source_sha256=SOURCE,native_sha256=IMAGE,original33_report=pin((out/"original33/report.json").read_bytes())if row else None,Torch_executed=False,native_executed=False,numerical_qualification_transferred=False,original35_qualified=False,same_image_F64_qualified=False)
    b=enc(result);put(out/"report.json",b);print(json.dumps(dict(status=result["status"],stages=result["original_stage_count"],failures=result["failures"],report=pin(b))),flush=True)
    return 0 if passed else 1
if __name__=="__main__":raise SystemExit(main())

