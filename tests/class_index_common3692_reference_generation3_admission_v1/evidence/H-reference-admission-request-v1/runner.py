"""Execute complete reference admission with unchanged historical numerical data."""
import argparse,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(p,value):
    raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with p.open("xb") as f:f.write(raw)
    need(p.read_bytes()==raw,"whole create-only result");return pin(raw)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original pure flags")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("source","config","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--config-sha256",required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);ledger={};modes={};identities={}
    def bind(path,wanted=None,mode=None):
        path=Path(path);need(path.is_absolute() and ".." not in path.parts,"absolute entire reference input")
        st=path.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not path.is_symlink(),"ordinary complete input")
        raw=path.read_bytes();end=path.lstat();keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
        need(len(raw)==st.st_size and all(getattr(st,k)==getattr(end,k) for k in keys),"complete stable input")
        actual=pin(raw);actualmode=stat.S_IMODE(end.st_mode);identity=tuple(getattr(end,k) for k in keys);name=str(path)
        if wanted is not None:need(actual=={k:wanted[k] for k in ("bytes","sha256")},"entire expected reference input "+name)
        if mode is not None:need(actualmode==mode,"entire original input mode "+name)
        need(ledger.setdefault(name,actual)==actual and modes.setdefault(name,actualmode)==actualmode and identities.setdefault(name,identity)==identity,"same complete physical input")
        return raw
    source=a.source.resolve(strict=True)
    lock_raw=bind(source/"source-lock.json",dict(bytes=13871,sha256="2ea04c04abb28e2f84981f5b121d4c3c173324befca86c48dbf09a18321e1a17"),0o644)
    lock=json.loads(lock_raw)
    need({p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}==set(lock["files"])|{"source-lock.json"},"complete frozen runtime source population")
    for name,want in lock["files"].items():bind(source/name,want,0o644)
    guard=module(source/"audit_guard.py","ND192_original_pure_audit")
    report=dict(schema="heptatorch.ND192.original-eleven-generation3-reference-rebind-actual.v1",status="FAIL_RETAINED",Torch_executed=False,native_executed=False,process_memory_accessed=False,mathematical_comparison_executed=False,old_current_custody_restored=False,public_numerical_qualification_granted=False,original_fourteen_field_qualification=False)
    try:
        raw=bind(a.config);need(pin(raw)["sha256"]==a.config_sha256,"complete caller frozen admission configuration");C=json.loads(raw)
        check=module(source/"source_check.py","ND192_full_independent_rebind_source")
        checked=check.verify(source,a.output/"source-admission.json")
        F=module(source/"reference_admission.py","ND192_complete_historical_reference_and_current_environment")
        data,proof=F.admit(C,bind,pin,need)
        need(proof["status"]=="PASS_COMPLETE_HISTORICAL_REFERENCE_WITH_EXPLICIT_NEW_CUSTODY" and proof["reference"]==dict(bytes=3860028,sha256="1397c8fd38af5df781fcc211b2bebb035196a971992197166bf0a7974c8deeeb") and (proof["cases"],proof["cycles"],proof["snapshots"])==(192,384,2850) and proof["reference_recollected"] is False and proof["old_current_custody_restored"] is False,"all unchanged historical reference observations and explicit current environment scope")
        original=bind(Path(C["reference_root"])/"actual/actual-provenance/spatial-class-index-report.json",proof["reference"])
        need(json.loads(original)==data,"complete original mathematical observations returned unmodified")
        proof_pin=save(a.output/"complete-reference-admission.json",proof)
        for path,want in list(ledger.items()):bind(Path(path),want,modes[path])
        need(guard.COUNTS==dict(process_attempts=0,Torch_import_attempts=0),"no process creation or Torch import during full binding")
        report.update(status="PASS_COMPLETE_HISTORICAL_REFERENCE_AND_DISTINCT_CURRENT_ENVIRONMENT",source_admission=pin((a.output/"source-admission.json").read_bytes()),complete_reference_admission=proof_pin,historical_reference=proof["reference"],cases=192,cycles=384,snapshots=2850,current_environment=proof["explicit_reference_environment_successor"]["new_environment"],complete_member_bijection=proof["explicit_reference_environment_successor"]["complete_member_bijection"],negative_controls=proof["explicit_reference_environment_successor"]["negative_controls"],complete_original_custody_reexecuted=True,all_inputs=ledger,input_modes=modes,audit=dict(guard.COUNTS),original_reference_observations_recollected=False,all_original_mathematical_predicates_unchanged=True)
    except BaseException:report["error"]=traceback.format_exc();report["audit"]=dict(guard.COUNTS)
    save(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
    return int(report["status"]!="PASS_COMPLETE_HISTORICAL_REFERENCE_AND_DISTINCT_CURRENT_ENVIRONMENT")
if __name__=="__main__":raise SystemExit(main())
